import { Link } from "react-router";

export default function HomePage() {
  return (
    <>
      <h1 className="text-3xl font-bold">Check your tender eligibility</h1>
      <p className="mt-2 text-gray-700">
        See which government tender requirements your business meets.
      </p>
      <Link
        to="/register"
        className="mt-6 inline-block rounded bg-blue-700 px-4 py-2 text-white hover:bg-blue-800"
      >
        Create an account
      </Link>
    </>
  );
}
