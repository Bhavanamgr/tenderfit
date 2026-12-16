export default function Field({ label, ...inputProps }) {
  return (
    <label className="block">
      {label}
      <input
        {...inputProps}
        className="mt-1 w-full rounded border border-gray-400 px-3 py-2"
      />
    </label>
  );
}
