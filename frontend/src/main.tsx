import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { api } from "./api";
import "./style.css";
import { Workspace } from "./workspace";

type Identity = { username: string; role: "candidate" | "recruiter" | "administrator" };
function App() {
  const [user, setUser] = useState<Identity | null>(null);
  const [register, setRegister] = useState(false);
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState("");
  async function enter(identity: Identity) {
    setUser(await api("workspace/" + identity.role));
  }
  useEffect(() => {
    api("session").then(data => data.username && enter(data)).catch(e => setError(e.message)).finally(() => setBusy(false));
  }, []);
  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const fields = Object.fromEntries(new FormData(event.currentTarget));
    setBusy(true);
    setError("");
    try {
      await enter(await api(register ? "register" : "login", fields));
    } catch (e) { setError((e as Error).message); }
    finally { setBusy(false); }
  }
  return <><header>HireFlow AI</header><main className={user?"signed-in":""}>{user ? <>
    <small>Signed in as {user.username}</small><h1>{user.role} workspace</h1>{user.role!=="administrator" && <Workspace user={user}/>}
    {user.role === "administrator" && <p><a href="/admin/">Open administration</a> · <a href="/research/">Research experiments</a></p>}
    <button onClick={async () => { try { await api("logout", {}); setUser(null); setError(""); } catch(e) { setError((e as Error).message); } }}>Sign out</button>
  </> : <><h1>{register ? "Create an account" : "Sign in"}</h1>
    <form onSubmit={submit}>
      <label>Username<input required name="username" autoComplete="username" maxLength={150}/></label>
      <label>Password<input required name="password" type="password" autoComplete={register ? "new-password" : "current-password"}/></label>
      {register && <label>Workspace<select name="role"><option value="candidate">Candidate</option><option value="recruiter">Recruiter</option></select></label>}
      <button disabled={busy}>{busy ? "Please wait…" : register ? "Create account" : "Sign in"}</button>
    </form><button className="link" onClick={() => { setRegister(!register); setError(""); }}>{register ? "Back to sign in" : "Create an account"}</button>
  </>}{error && <p role="alert">{error}</p>}</main></>;
}
createRoot(document.getElementById("root")!).render(<App/>);
