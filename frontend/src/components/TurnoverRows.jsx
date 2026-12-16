import Field from "./Field.jsx";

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
    <fieldset className="space-y-4">
      <legend className="text-lg font-bold">Annual turnover</legend>
      {rows.map((row, index) => (
        <div key={row.year_start} className="flex flex-wrap items-start gap-4">
          <label className="block">
            Financial year
            <select
              value={row.year_start}
              onChange={(event) => updateRow(index, { year_start: Number(event.target.value) })}
              className="mt-1 block rounded border border-gray-400 px-3 py-2"
            >
              {YEARS.filter((year) => year === row.year_start || !usedYears.includes(year)).map(
                (year) => <option key={year} value={year}>{yearLabel(year)}</option>,
              )}
            </select>
          </label>
          <div>
            <Field
              label="Turnover in rupees"
              type="number"
              min="0"
              step="0.01"
              required
              value={row.amount}
              onChange={(event) => updateRow(index, { amount: event.target.value })}
            />
            {row.amount && <p className="text-sm text-gray-600">{rupees.format(row.amount)}</p>}
          </div>
          <button
            type="button"
            onClick={() => onChange(rows.filter((_, i) => i !== index))}
            className="mt-8 text-red-700 hover:underline"
          >
            Remove
          </button>
        </div>
      ))}
      {nextYear && (
        <button
          type="button"
          onClick={() => onChange([...rows, { year_start: nextYear, amount: "" }])}
          className="text-blue-700 hover:underline"
        >
          Add a year
        </button>
      )}
    </fieldset>
  );
}