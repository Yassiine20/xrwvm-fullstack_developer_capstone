import { useSubmission } from "../../api";

export default function Register() {
  const { submit, busy, error } = useSubmission("register", "/dealers");
  return <form className="panel" onSubmit={submit}>
    <h1>Register</h1>
    <label>Username<input name="userName" required maxLength="150" autoComplete="username" /></label>
    <div className="pair">
      <label>First Name<input name="firstName" required maxLength="150" autoComplete="given-name" /></label>
      <label>Last Name<input name="lastName" required maxLength="150" autoComplete="family-name" /></label>
    </div>
    <label>Email<input type="email" name="email" required maxLength="254" autoComplete="email" /></label>
    <label>Password<input type="password" name="password" required minLength="8" autoComplete="new-password" /></label>
    <small>Use at least eight characters and avoid common passwords.</small>
    {error && <p role="alert">{error}</p>}
    <button disabled={busy}>Register</button>
    <a href="/login">Already registered? Log in</a>
  </form>;
}
