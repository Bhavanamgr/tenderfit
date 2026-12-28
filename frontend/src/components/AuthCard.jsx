import { Card } from "./ui.jsx";

export default function AuthCard({ title, description, children, footer }) {
  return (
    <div className="mx-auto w-full max-w-md py-4">
      <Card>
        <h1 className="text-2xl font-bold tracking-tight">{title}</h1>
        {description && <p className="mt-1 text-sm text-slate-600">{description}</p>}
        <div className="mt-6">{children}</div>
      </Card>
      {footer && <p className="mt-4 text-center text-sm text-slate-600">{footer}</p>}
    </div>
  );
}
