import Field from "./Field.jsx";
import { todayInIndia } from "../dates.js";
import { Button, Card, CardHeader, EmptyState } from "./ui.jsx";

function ListRows({ title, description, addLabel, emptyTitle, fields, emptyRow, rows, onChange }) {
  function updateRow(index, name, value) {
    onChange(rows.map((row, i) => (i === index ? { ...row, [name]: value || null } : row)));
  }

  return (
    <Card>
      <CardHeader
        title={title}
        description={description}
        actions={
          <Button type="button" variant="secondary" onClick={() => onChange([...rows, emptyRow])}>
            {addLabel}
          </Button>
        }
      />
      {rows.length === 0 ? (
        <EmptyState title={emptyTitle} />
      ) : (
        <div className="space-y-4">
          {rows.map((row, index) => (
            <div key={index} className="rounded-lg border border-slate-200 bg-slate-50/60 p-4">
              <div className="grid gap-4 sm:grid-cols-2">
                {fields.map(({ name, ...inputProps }) => (
                  <Field
                    key={name}
                    {...inputProps}
                    value={row[name] ?? ""}
                    onChange={(event) => updateRow(index, name, event.target.value)}
                  />
                ))}
              </div>
              <div className="mt-3 flex justify-end">
                <Button
                  type="button"
                  variant="danger"
                  onClick={() => onChange(rows.filter((_, i) => i !== index))}
                >
                  Remove
                </Button>
              </div>
            </div>
          ))}
        </div>
      )}
    </Card>
  );
}

export function CertificationRows({ rows, onChange }) {
  return (
    <ListRows
      title="Certifications"
      description="For example ISO 9001. Add the expiry date so expired certificates can be spotted."
      addLabel="Add a certificate"
      emptyTitle="No certificates added"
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
      description="Completed work that can count as 'similar work' in a tender."
      addLabel="Add a project"
      emptyTitle="No projects added"
      emptyRow={{ title: null, category: null, value: null, completed_on: null }}
      fields={[
        { name: "title", label: "Project title", required: true, maxLength: 300 },
        { name: "category", label: "Type of work, such as road or building", required: true, maxLength: 100 },
        { name: "value", label: "Value in rupees", type: "number", min: "0", step: "0.01", required: true },
        { name: "completed_on", label: "Completed on (optional)", type: "date", max: todayInIndia() },
      ]}
      rows={rows}
      onChange={onChange}
    />
  );
}
