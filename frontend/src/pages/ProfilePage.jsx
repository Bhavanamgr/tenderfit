import { useAuth } from "../context/AuthContext.jsx";

export default function ProfilePage() {
  const { user } = useAuth();
  return (
    <>
      <h1 className="text-2xl font-bold">Business profile</h1>
      <p className="mt-2 text-gray-700">You are logged in as {user.email}.</p>
    </>
  );
}
