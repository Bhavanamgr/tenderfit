import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

ELIGIBLE = "ELIGIBLE"
NOT_ELIGIBLE = "NOT_ELIGIBLE"
UNCLEAR = "UNCLEAR"


@dataclass
class RuleResult:
    result: str
    explanation: str


def format_rupees(amount) -> str:
    amount = Decimal(amount)
    if amount >= 10_000_000:
        return f"Rs {(amount / 10_000_000).quantize(Decimal('0.01')).normalize():f} crore"
    if amount >= 100_000:
        return f"Rs {(amount / 100_000).quantize(Decimal('0.01')).normalize():f} lakh"
    return f"Rs {amount:,.0f}"


def financial_year_label(year_start: int) -> str:
    return f"{year_start}-{str(year_start + 1)[-2:]}"


def last_completed_financial_year(today: date) -> int:
    # An Indian financial year runs from 1 April to 31 March.
    current_year_start = today.year if today.month >= 4 else today.year - 1
    return current_year_start - 1


def full_years_between(start: date, end: date) -> int:
    years = end.year - start.year
    if (end.month, end.day) < (start.month, start.day):
        years -= 1
    return years


def simplify(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def check_turnover(requirement, profile, today: date) -> RuleResult:
    if requirement.amount_rupees is None:
        return RuleResult(UNCLEAR, "The required turnover amount could not be read from the tender.")

    year_count = requirement.years or 3
    last_year = last_completed_financial_year(today)
    needed_years = [last_year - i for i in range(year_count)]
    turnover_by_year = {row.year_start: Decimal(row.amount) for row in profile.turnovers}

    missing = [year for year in needed_years if year not in turnover_by_year]
    if missing:
        labels = ", ".join(financial_year_label(year) for year in missing)
        return RuleResult(UNCLEAR, f"Turnover is missing in your profile for {labels}.")

    average = sum(turnover_by_year[year] for year in needed_years) / year_count
    required = Decimal(requirement.amount_rupees)
    if average >= required:
        return RuleResult(
            ELIGIBLE,
            f"Your average turnover over the last {year_count} years is {format_rupees(average)}, "
            f"which meets the required {format_rupees(required)}.",
        )
    return RuleResult(
        NOT_ELIGIBLE,
        f"Your average turnover over the last {year_count} years is {format_rupees(average)}, "
        f"below the required {format_rupees(required)}.",
    )


def check_experience(requirement, profile, today: date) -> RuleResult:
    if requirement.years is None:
        return RuleResult(UNCLEAR, "The required years of experience could not be read from the tender.")
    if profile.started_on is None:
        return RuleResult(UNCLEAR, "Your business start date is not in your profile.")

    years_in_business = full_years_between(profile.started_on, today)
    if years_in_business < 0:
        return RuleResult(UNCLEAR, "Your business start date is in the future. Please correct it in your profile.")
    if years_in_business >= requirement.years:
        return RuleResult(
            ELIGIBLE,
            f"Your business has {years_in_business} years of experience; {requirement.years} are required.",
        )
    return RuleResult(
        NOT_ELIGIBLE,
        f"Your business has {years_in_business} years of experience, but {requirement.years} are required.",
    )


def check_similar_work(requirement, profile, today: date) -> RuleResult:
    if requirement.amount_rupees is None:
        return RuleResult(UNCLEAR, "The required project value could not be read from the tender.")
    if not profile.projects:
        return RuleResult(UNCLEAR, "No past projects are listed in your profile.")

    required = Decimal(requirement.amount_rupees)
    window = requirement.years or 7
    earliest = date(today.year - window, today.month, min(today.day, 28))

    big_enough = [project for project in profile.projects if Decimal(project.value) >= required]
    if not big_enough:
        return RuleResult(NOT_ELIGIBLE, f"None of your projects is worth at least {format_rupees(required)}.")

    recent = [p for p in big_enough if p.completed_on is not None and p.completed_on >= earliest]
    if recent:
        project = recent[0]
        # Code can check the value and the date, but not whether the work is
        # "similar", so the user has to confirm that part.
        return RuleResult(
            UNCLEAR,
            f'"{project.title}" ({format_rupees(project.value)}, completed '
            f"{project.completed_on:%d %b %Y}) meets the value and time limit. "
            "Confirm it is the kind of work this tender asks for.",
        )
    if any(project.completed_on is None for project in big_enough):
        return RuleResult(UNCLEAR, "A project meets the value, but its completion date is missing.")
    return RuleResult(
        NOT_ELIGIBLE,
        f"Your projects worth at least {format_rupees(required)} were completed more than {window} years ago.",
    )


def check_certification(requirement, profile, today: date) -> RuleResult:
    if not requirement.certificate_name:
        return RuleResult(UNCLEAR, "The certificate name could not be read from the tender.")

    wanted = simplify(requirement.certificate_name)
    for certificate in profile.certifications:
        have = simplify(certificate.name)
        # Both names need a few characters, so a bare "ISO" doesn't match every ISO certificate.
        if min(len(have), len(wanted)) >= 4 and (have in wanted or wanted in have):
            if certificate.valid_until is not None and certificate.valid_until < today:
                return RuleResult(
                    NOT_ELIGIBLE,
                    f"Your {certificate.name} certificate expired on {certificate.valid_until:%d %b %Y}.",
                )
            if certificate.valid_until is None:
                return RuleResult(
                    ELIGIBLE,
                    f"You have {certificate.name}. Its expiry date is not in your profile, so check it is still valid.",
                )
            return RuleResult(
                ELIGIBLE, f"You have {certificate.name}, valid until {certificate.valid_until:%d %b %Y}."
            )
    return RuleResult(
        UNCLEAR, f"{requirement.certificate_name} is not in your profile. Add it if your business has it."
    )


def check_registration(requirement, profile, today: date) -> RuleResult:
    text = f"{requirement.description} {requirement.source_quote}".lower()
    if "gst" in text:
        if profile.gstin:
            return RuleResult(ELIGIBLE, "Your GSTIN is in your profile. Make sure the registration is active.")
        return RuleResult(UNCLEAR, "Your GSTIN is not in your profile.")
    if "udyam" in text or "msme" in text:
        if profile.udyam_number:
            return RuleResult(ELIGIBLE, "Your Udyam registration number is in your profile.")
        return RuleResult(UNCLEAR, "Your Udyam registration number is not in your profile.")
    return RuleResult(UNCLEAR, "This registration cannot be checked automatically. Please check it yourself.")


CHECKS = {
    "turnover": check_turnover,
    "experience": check_experience,
    "similar_work": check_similar_work,
    "certification": check_certification,
    "registration": check_registration,
}


def check_requirement(requirement, profile, today: date) -> RuleResult:
    if not requirement.quote_verified:
        return RuleResult(
            UNCLEAR, "The AI's quote could not be found on the tender page, so please review this requirement first."
        )
    check = CHECKS.get(requirement.category)
    if check is None:
        return RuleResult(UNCLEAR, "This condition cannot be checked automatically. Please review it yourself.")
    return check(requirement, profile, today)


def overall_result(checked: list[tuple[object, RuleResult]]) -> str:
    mandatory_results = [result.result for requirement, result in checked if requirement.is_mandatory]
    if NOT_ELIGIBLE in mandatory_results:
        return NOT_ELIGIBLE
    if not mandatory_results or UNCLEAR in mandatory_results:
        return UNCLEAR
    return ELIGIBLE
