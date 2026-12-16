import Field from "./Field.jsx";

function ListRows({ title, addLabel, fields, emptyRow, rows, onChange }) {
  function updateRow(index, name, value) {
    onChange(rows.map((row, i) => (i === index ? { ...row, [name]: value || null } : row)));
  }

  return (
    <fieldset className="space-y-4">
      <legend className="text-lg font-bold">{title}</legend>
      {rows.map((row, index) => (
        <div key={index} className="space-y-3 rounded border border-gray-300 p-4">
          {fields.map(({ name, ...inputProps }) => (
            <Field
              key={name}
              {...inputProps}
              value={row[name] ?? ""}
              onChange={(event) => updateRow(index, name, event.target.value)}
            />
          ))}
          <button
            type="button"
            onClick={() => onChange(rows.filter((_, i) => i !== index))}
            className="text-red-700 hover:underline"
          >
            Remove
          </button>
        </div>
      ))}
      <button
        type="button"
        onClick={() => onChange([...rows, emptyRow])}
        className="text-blue-700 hover:underline"
      >
        {addLabel}
      </button>
    </fieldset>
  );
}

export function CertificationRows({ rows, onChange }) {
  return (
    <ListRows
      title="Certifications"
      addLabel="Add a certificate"
      emptyRow={{ name: null, number: null, valid_until: null }}
      fields={[
        { name: "name", label: "Certificate name", required: true, maxLength: 200 },
        { name: "number", label: "Certificate number (optional)", maxLength: 100 },
        { name: "valid_until", label: "Valid until (optional)", type: "date" },
      ]}
      rows={rows}
      onChange={onChange}
    />
  );
}

export function ProjectRows({ rows, onChange }) {
  return (
    <ListRows
      title="Past projects"
      addLabel="Add a project"
      emptyRow={{ title: null, category: null, value: null, completed_on: null }}
      fields={[
        { name: "title", label: "Project title", required: true, maxLength: 300 },
        { name: "category", label: "Type of work, such as road or building", required: true, maxLength: 100 },
        { name: "value", label: "Value in rupees", type: "number", min: "0", step: "0.01", required: true },
        { name: "completed_on", label: "Completed on (optional)", type: "date" },
      ]}
      rows={rows}
      onChange={onChange}
    />
  );
}