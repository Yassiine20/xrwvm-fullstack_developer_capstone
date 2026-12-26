import { useSubmission } from "../../api";

export default function Login() {
  const { submit, busy, error } = useSubmission("login", "/dealers");
  return <form className="panel" onSubmit={submit}>
    <h1>Login</h1>
    <label>Username<input name="userName" required autoComplete="username" /></label>
    <label>Password<input type="password" name="password" required autoComplete="current-password" /></label>
    {error && <p role="alert">{error}</p>}
    <button disabled={busy}>Login</button>
    <a href="/register">Create an account</a>
  </form>;
}
