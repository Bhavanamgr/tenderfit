export const inputClass =
  "mt-1.5 block w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 shadow-sm placeholder:text-slate-400 focus:border-navy-600 focus:outline-none focus:ring-2 focus:ring-navy-600/20";

export default function Field({ label, hint, ...inputProps }) {
  return (
    <label className="block text-sm font-medium text-slate-700">
      {label}
      <input {...inputProps} className={inputClass} />
      {hint && <span className="mt-1 block text-xs font-normal text-slate-500">{hint}</span>}
    </label>
  );
}

export function SelectField({ label, children, ...selectProps }) {
  return (
    <label className="block text-sm font-medium text-slate-700">
      {label}
      <select {...selectProps} className={inputClass}>
        {children}
      </select>
    </label>
  );
}
