import Field, { SelectField } from "./Field.jsx";
import { Button, Card, CardHeader, EmptyState } from "./ui.jsx";

const rupees = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR" });

const today = new Date();
const currentYear = today.getMonth() >= 3 ? today.getFullYear() : today.getFullYear() - 1;
const YEARS = Array.from({ length: 10 }, (_, index) => currentYear - index);

function yearLabel(year) {
  return `${year}-${String(year + 1).slice(-2)}`;
}

export default function TurnoverRows({ rows, onChange }) {
  const usedYears = rows.map((row) => row.year_start);
  const nextYear = YEARS.find((year) => !usedYears.includes(year));

  function updateRow(index, changes) {
    onChange(rows.map((row, i) => (i === index ? { ...row, ...changes } : row)));
  }

  return (
    <Card>
      <CardHeader
        title="Annual turnover"
        description="Tenders usually ask for the last three completed financial years (April to March)."
        actions={
          nextYear && (
            <Button
              type="button"
              variant="secondary"
              onClick={() => onChange([...rows, { year_start: nextYear, amount: "" }])}
            >
              Add a year
            </Button>
          )
        }
      />
      {rows.length === 0 ? (
        <EmptyState title="No turnover added yet">Add at least the last three financial years.</EmptyState>
      ) : (
        <div className="divide-y divide-slate-100">
          {rows.map((row, index) => (
            <div key={row.year_start} className="grid items-start gap-4 py-4 first:pt-0 last:pb-0 sm:grid-cols-[180px_1fr_auto]">
              <SelectField
                label="Financial year"
                value={row.year_start}
                onChange={(event) => updateRow(index, { year_start: Number(event.target.value) })}
              >
                {YEARS.filter((year) => year === row.year_start || !usedYears.includes(year)).map((year) => (
                  <option key={year} value={year}>{yearLabel(year)}</option>
                ))}
              </SelectField>
              <Field
                label="Turnover in rupees"
                hint={row.amount ? rupees.format(row.amount) : "Numbers only, for example 7000000"}
                type="number"
                min="0"
                step="0.01"
                required
                value={row.amount}
                onChange={(event) => updateRow(index, { amount: event.target.value })}
              />
              <Button
                type="button"
                variant="danger"
                className="sm:mt-6"
                onClick={() => onChange(rows.filter((_, i) => i !== index))}
              >
                Remove
              </Button>
            </div>
          ))}
        </div>
      )}
    </Card>
  );
}
