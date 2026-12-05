import { Matching } from "./matching";
import React, { useEffect, useState } from "react";
import { api } from "./api";

type Row = Record<string, any>;
type Field = string | [string, string | string[]];
type Save = (values: Row) => Promise<void>;
const title = (s: string) =>
  s.replaceAll("_", " ").replace(/^./, (c) => c.toUpperCase());

function Editor({
  fields,
  initial = {},
  save,
  label = "Save",
}: {
  fields: Field[];
  initial?: Row;
  save: Save;
  label?: string;
}) {
  const [error, setError] = useState(""),
    [busy, setBusy] = useState(false);
  async function submit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget,
      values: Row = {};
    for (const [key, value] of new FormData(form)) values[key] = value;
    setBusy(true);
    setError("");
    try {
      await save(values);
      if (!initial.id) form.reset();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <form className="editor" onSubmit={submit}>
      {fields.map((f) => {
        const [key, type] = typeof f === "string" ? [f, "text"] : f;
        const required = key.endsWith("*"),
          name = key.replace("*", "");
        const props = {
          name,
          required,
          "aria-label": title(name) + (required ? " *" : ""),
          defaultValue: initial[name] ?? undefined,
        };
        return (
          <label key={name}>
            {title(name)}
            {required ? " *" : ""}
            {Array.isArray(type) ? (
              <select {...props}>
                {type.map((x) => (
                  <option key={x}>{x}</option>
                ))}
              </select>
            ) : type === "textarea" ? (
              <textarea {...props} rows={3} />
            ) : (
              <input
                {...props}
                type={type}
                accept={type === "file" ? ".pdf,.docx" : undefined}
              />
            )}
          </label>
        );
      })}
      <button disabled={busy}>{busy ? "Saving…" : label}</button>
      {error && <p role="alert">{error}</p>}
    </form>
  );
}

function useData(path: string, revision: number) {
  const [state, set] = useState<{ data?: any; error?: string; key: string }>({
    key: "",
  });
  const key = path + "#" + revision;
  useEffect(() => {
    let active = true;
    const load = () =>
      api(path)
        .then((data) => {
          if (active) set({ data, key });
        })
        .catch((e) => {
          if (active) set({ error: e.message, key });
        });
    load();
    const timer = path.startsWith("versions")
      ? setInterval(load, 2500)
      : undefined;
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, [path, key]);
  return state.key === key ? state : { key };
}

function Collection({
  path,
  rev,
  render,
  filters,
  job,
}: {
  path: string;
  rev: number;
  render: (r: Row) => React.ReactNode;
  filters?: string[];
  job?: string;
}) {
  const [search, S] = useState(""),
    [page, P] = useState(1),
    [filter, F] = useState(""),
    [order, O] = useState("-id");
  const params = new URLSearchParams({
    search,
    page: String(page),
    ordering: order,
    ...(job ? { job } : {}),
    ...(filter ? { [path === "jobs" ? "status" : "stage"]: filter } : {}),
  });
  const { data, error } = useData(path + "?" + params, rev);
  return (
    <>
      <div className="tools">
        <label>
          Search
          <input
            value={search}
            onChange={(e) => {
              S(e.target.value);
              P(1);
            }}
          />
        </label>
        {filters && (
          <label>
            Filter
            <select
              value={filter}
              onChange={(e) => {
                F(e.target.value);
                P(1);
              }}
            >
              <option value="">All</option>
              {filters.map((x) => (
                <option key={x}>{x}</option>
              ))}
            </select>
          </label>
        )}
        <label>
          Order
          <select
            value={order}
            onChange={(e) => {
              O(e.target.value);
              P(1);
            }}
          >
            <option value="-id">Newest</option>
            <option value="id">Oldest</option>
          </select>
        </label>
      </div>
      {error ? (
        <p role="alert">{error}</p>
      ) : !data ? (
        <p>Loading…</p>
      ) : (
        <>
          {data.results.length === 0 && <p>No records found.</p>}
          {data.results.map((r: Row) => (
            <article key={r.id}>{render(r)}</article>
          ))}
          <footer>
            <span>{data.count} records</span>
            <button disabled={!data.previous} onClick={() => P(page - 1)}>
              Previous
            </button>
            <button disabled={!data.next} onClick={() => P(page + 1)}>
              Next
            </button>
          </footer>
        </>
      )}
    </>
  );
}

const profileFields: Field[] = [
  "headline",
  ["summary", "textarea"],
  "location",
  ["email", "email"],
  "phone",
  ["portfolio", "url"],
  ["professional_link", "url"],
];
const entryFields: Field[] = [
  [
    "kind",
    [
      "education",
      "experience",
      "technical skill",
      "soft skill",
      "project",
      "certification",
    ],
  ],
  "title*",
  "institution",
  ["description", "textarea"],
  ["start", "date"],
  ["end", "date"],
  ["url", "url"],
];
const orgFields: Field[] = [
  "name*",
  ["description", "textarea"],
  ["website", "url"],
  "location",
  "industry",
  ["logo_url", "url"],
];
const jobFields: Field[] = [
  "title*",
  ["description*", "textarea"],
  "department",
  "location",
  ["mode", ["onsite", "hybrid", "remote"]],
  "employment",
  "experience",
  "education",
  ["salary_min", "number"],
  ["salary_max", "number"],
  ["deadline", "date"],
  ["mandatory_requirements", "textarea"],
  ["preferred_requirements", "textarea"],
];
function jobInput(v: Row) {
  const requirements: Row[] = [];
  for (const [field, mandatory] of [
    ["mandatory_requirements", true],
    ["preferred_requirements", false],
  ] as const) {
    for (const text of String(v[field])
      .split("\n")
      .map((s) => s.trim())
      .filter(Boolean))
      requirements.push({ text, mandatory, position: requirements.length });
    delete v[field];
  }
  for (const key of ["salary_min", "salary_max", "deadline"])
    if (!v[key]) v[key] = null;
  return { ...v, employment: v.employment || "Full time", requirements };
}

const stages = [
  "Applied",
  "Under Review",
  "Shortlisted",
  "Interview",
  "Offered",
  "Hired",
  "Rejected",
  "Withdrawn",
];
const next: Record<string, string[]> = {
  Applied: ["Under Review", "Rejected"],
  "Under Review": ["Shortlisted", "Rejected"],
  Shortlisted: ["Interview", "Rejected"],
  Interview: ["Offered", "Rejected"],
  Offered: ["Hired", "Rejected"],
};
async function all(path: string) {
  const rows: Row[] = [];
  for (let page = 1; ; page++) {
    const data = await api(path + "?page=" + page);
    rows.push(...data.results);
    if (!data.next) return rows;
  }
}
function Options({
  resource,
  rev,
  children,
}: {
  resource: string;
  rev: number;
  children: (rows: Row[]) => React.ReactNode;
}) {
  const [rows, set] = useState<Row[]>(),
    [err, E] = useState("");
  useEffect(() => {
    let active = true;
    all(resource)
      .then((x) => {
        if (active) set(x);
      })
      .catch((e) => {
        if (active) E(e.message);
      });
    return () => {
      active = false;
    };
  }, [resource, rev]);
  return err ? (
    <p role="alert">{err}</p>
  ) : rows ? (
    <>{children(rows)}</>
  ) : (
    <p>Loading…</p>
  );
}

export function Workspace({
  user,
}: {
  user: { username: string; role: string };
}) {
  const candidate = user.role === "candidate",
    nav = candidate
      ? [
          "Overview",
          "My Profile",
          "My Resumes",
          "Explore Jobs",
          "My Applications",
          "Settings",
        ]
      : [
          "Overview",
          "Organization",
          "Team",
          "Jobs",
          "Applicants",
          "Pipeline",
          "Matching",
          "Settings",
        ];
  const [jobFilter, J] = useState("");
  const current = () =>
    decodeURIComponent(location.hash.slice(1)) || "Overview";
  const [tab, T] = useState(current),
    [rev, R] = useState(0),
    [message, M] = useState("");
  useEffect(() => {
    const change = () => {
      T(current());
      M("");
    };
    window.addEventListener("hashchange", change);
    return () => window.removeEventListener("hashchange", change);
  }, []);
  const refresh = () => R((x) => x + 1);
  async function write(path: string, body: object, method?: string) {
    await api(path, body, method);
    refresh();
    M("Changes saved.");
  }
  const act = (work: () => Promise<void>) => {
    M("");
    work().catch((e) => M(e.message));
  };
  const profile = useData(candidate ? "profile" : "organizations", rev);
  const summary = useData("summary", rev);
  const view = nav.includes(tab) ? tab : "Overview";
  function profilePage() {
    const p = profile.data;
    if (!p) return <p>{profile.error || "Loading profile…"}</p>;
    const entrySave = (id?: number) => async (v: Row) => {
      await write(
        id ? "entries/" + id : "entries",
        { ...v, start: v.start || null, end: v.end || null },
        id ? "PATCH" : "POST",
      );
    };
    return (
      <>
        <p>
          Profile completeness <strong>{p.completion}%</strong>
        </p>
        <progress max="100" value={p.completion} />
        <Editor
          fields={profileFields}
          initial={p}
          save={(v) => write("profile", v)}
          label="Save profile"
        />
        <h3>Qualifications and skills</h3>
        {p.entries.map((e: Row) => (
          <details key={e.id}>
            <summary>
              {e.title} · {e.kind}
            </summary>
            <Editor fields={entryFields} initial={e} save={entrySave(e.id)} />
            <button
              onClick={() =>
                confirm("Remove this record?") &&
                act(() => write("entries/" + e.id, {}, "DELETE"))
              }
            >
              Remove record
            </button>
          </details>
        ))}
        <details>
          <summary>Add profile record</summary>
          <Editor fields={entryFields} save={entrySave()} label="Add record" />
        </details>
      </>
    );
  }
  return (
    <section className="workspace">
      <nav aria-label="Workspace">
        {nav.map((x) => (
          <a
            href={"#" + encodeURIComponent(x)}
            key={x}
            aria-current={x === view ? "page" : undefined}
          >
            {x}
          </a>
        ))}
      </nav>
      <div className="panel">
        <h2>{view}</h2>
        {message && <p role="status">{message}</p>}
        {view === "Overview" && (
          <div className="metrics">
            {summary.error ||
              (!summary.data
                ? "Loading…"
                : Object.entries(summary.data).map(([k, v]) => (
                    <article key={k}>
                      <small>{title(k)}</small>
                      <strong>{String(v)}</strong>
                    </article>
                  )))}
          </div>
        )}
        {view === "Settings" && (
          <article>
            <h3>Account</h3>
            <p>
              {user.username} · {user.role}
            </p>
          </article>
        )}
        {view === "My Profile" && profilePage()}
        {view === "My Resumes" && (
          <>
            <p>
              Reuse a label to upload a new version. PDF or DOCX, up to 5 MiB.
            </p>
            <Editor
              fields={["label*", ["file*", "file"]]}
              label="Upload resume"
              save={async (v) => {
                const body = new FormData();
                body.append("file", v.file);
                body.append("label", v.label);
                await write("versions", body);
              }}
            />
            <Collection
              path="versions"
              rev={rev}
              render={(r) => (
                <>
                  <h3>
                    {r.label} · Version {r.number}
                  </h3>
                  <p>
                    {r.filename} · {r.status}
                  </p>
                  {r.error && <p>{r.error}</p>}
                  <details>
                    <summary>Extracted text</summary>
                    <pre>{r.text || "No text available yet."}</pre>
                  </details>
                  <a href={"/api/v1/versions/" + r.id + "/download/"}>
                    Download resume
                  </a>
                </>
              )}
            />
          </>
        )}
        {(view === "Organization" || view === "Team") && (
          <>
            {view === "Organization" && (
              <details>
                <summary>Create organization</summary>
                <Editor
                  fields={orgFields}
                  save={(v) => write("organizations", v)}
                  label="Create organization"
                />
              </details>
            )}
            <Options resource="organizations" rev={rev}>
              {(rows) =>
                rows.length ? (
                  rows.map((o) => (
                    <article key={o.id}>
                      <h3>{o.name}</h3>
                      <Team
                        org={o}
                        rev={rev}
                        username={user.username}
                        settings={view === "Organization"}
                        write={write}
                      />
                    </article>
                  ))
                ) : (
                  <p>Create an organization to manage your team.</p>
                )
              }
            </Options>
          </>
        )}
        {(view === "Jobs" || view === "Explore Jobs") && (
          <>
            {!candidate && (
              <Options resource="organizations" rev={rev}>
                {(rows) =>
                  rows
                    .filter((o) => o.my_role !== "reviewer")
                    .map((o) => (
                      <details key={o.id}>
                        <summary>Create job for {o.name}</summary>
                        <Editor
                          fields={jobFields}
                          save={(v) =>
                            write("jobs", {
                              ...jobInput(v),
                              organization: o.id,
                            })
                          }
                          label="Save draft"
                        />
                      </details>
                    ))
                }
              </Options>
            )}
            <Collection
              path="jobs"
              rev={rev}
              filters={candidate ? undefined : ["draft", "published", "closed"]}
              render={(j) => (
                <>
                  <small>
                    {j.company} · {j.status}
                  </small>
                  <h3>{j.title}</h3>
                  <p>{j.description}</p>
                  <p>
                    {[
                      j.location,
                      j.mode,
                      j.employment,
                      j.department,
                      j.experience,
                      j.education,
                      j.deadline,
                    ]
                      .filter(Boolean)
                      .join(" · ")}
                  </p>
                  <ul>
                    {j.requirements.map((r: Row) => (
                      <li key={r.id}>
                        {r.text} · {r.mandatory ? "Mandatory" : "Preferred"}
                      </li>
                    ))}
                  </ul>
                  {candidate ? (
                    <Options resource="versions" rev={rev}>
                      {(versions) => {
                        const ready = versions.filter(
                          (v) => v.status === "ready",
                        );
                        return ready.length ? (
                          <Editor
                            fields={[
                              [
                                "resume_version",
                                ready.map(
                                  (v) =>
                                    v.id + " · " + v.label + " v" + v.number,
                                ),
                              ],
                            ]}
                            save={(v) =>
                              write("applications", {
                                job: j.id,
                                version: parseInt(v.resume_version),
                              })
                            }
                            label="Apply"
                          />
                        ) : (
                          <p>Upload a resume to apply.</p>
                        );
                      }}
                    </Options>
                  ) : (
                    <>
                      <p>{j.applicant_count} applicants</p>
                      {j.status !== "closed" && j.my_role !== "reviewer" && (
                        <>
                          <details>
                            <summary>Edit job</summary>
                            <Editor
                              fields={jobFields}
                              initial={{
                                ...j,
                                ...Object.fromEntries(
                                  ["mandatory", "preferred"].map((k, i) => [
                                    k + "_requirements",
                                    j.requirements
                                      .filter((r: Row) => r.mandatory === !i)
                                      .map((r: Row) => r.text)
                                      .join("\n"),
                                  ]),
                                ),
                              }}
                              save={(v) =>
                                write("jobs/" + j.id, jobInput(v), "PATCH")
                              }
                            />
                          </details>
                          <button
                            onClick={() => {
                              if (
                                j.status === "draft" ||
                                confirm("Close applications for this job?")
                              )
                                act(() =>
                                  write("jobs/" + j.id + "/transition", {
                                    status:
                                      j.status === "draft"
                                        ? "published"
                                        : "closed",
                                  }),
                                );
                            }}
                          >
                            {j.status === "draft" ? "Publish job" : "Close job"}
                          </button>
                        </>
                      )}
                    </>
                  )}
                </>
              )}
            />
          </>
        )}
        {view === "Matching" && <Options resource="jobs" rev={rev}>{rows=><Matching jobs={rows.map(j=>({id:j.id,title:j.title,company:j.company,status:j.status,my_role:j.my_role}))}/>}</Options>}
        {view === "Pipeline" && (
          <Options resource="jobs" rev={rev}>
            {(rows) => (
              <label>
                Vacancy
                <select value={jobFilter} onChange={(e) => J(e.target.value)}>
                  <option value="">All vacancies</option>
                  {rows.map((j) => (
                    <option key={j.id} value={j.id}>
                      {j.company} · {j.title}
                    </option>
                  ))}
                </select>
              </label>
            )}
          </Options>
        )}
        {["Applicants", "My Applications", "Pipeline"].includes(view) && (
          <Collection
            key={view + jobFilter}
            job={view === "Pipeline" ? jobFilter : undefined}
            path="applications"
            filters={stages}
            rev={rev}
            render={(r) => (
              <>
                <small>
                  {r.username} · Resume version {r.resume_version}
                </small>
                <h3>{r.title}</h3>
                <p>
                  <b>{r.stage}</b>
                </p>
                <a href={"/api/v1/versions/" + r.version + "/download/"}>
                  Download submitted resume
                </a>
                <details>
                  <summary>Application history</summary>
                  <ol>
                    {r.events.map((e: Row) => (
                      <li key={e.created}>
                        {e.stage} · {new Date(e.created).toLocaleString()}{" "}
                        {e.reason}
                      </li>
                    ))}
                  </ol>
                </details>
                {candidate ? (
                  next[r.stage] && (
                    <button
                      onClick={() =>
                        confirm("Withdraw this application?") &&
                        act(() =>
                          write("applications/" + r.id + "/transition", {
                            stage: "Withdrawn",
                          }),
                        )
                      }
                    >
                      Withdraw application
                    </button>
                  )
                ) : (
                  <>
                    {next[r.stage] && r.my_role !== "reviewer" && (
                      <Editor
                        fields={[["stage", next[r.stage]], "reason"]}
                        save={(v) =>
                          write("applications/" + r.id + "/transition", v)
                        }
                        label="Update stage"
                      />
                    )}
                    <CandidateDetails id={r.id} rev={rev} />
                    <Notes id={r.id} rev={rev} write={write} />
                  </>
                )}
              </>
            )}
          />
        )}
      </div>
    </section>
  );
}

type Writer = (path: string, body: object, method?: string) => Promise<void>;
function Team({
  org,
  rev,
  username,
  settings,
  write,
}: {
  org: Row;
  rev: number;
  username: string;
  settings: boolean;
  write: Writer;
}) {
  const path = "organizations/" + org.id + "/team";
  const { data, error } = useData(path, rev);
  if (!data) return <p>{error || "Loading team…"}</p>;
  const manage = ["owner", "admin"].includes(
    data.find((r: Row) => r.username === username)?.role,
  );
  if (settings)
    return (
      <>
        <p>
          {org.active ? "Active" : "Inactive"} · {org.industry} {org.location}
        </p>
        <p>{org.description}</p>
        {manage && (
          <details>
            <summary>Edit company</summary>
            <Editor
              initial={{ ...org, status: org.active ? "Active" : "Inactive" }}
              fields={[...orgFields, ["status", ["Active", "Inactive"]]]}
              save={({ status, ...v }) =>
                write(
                  "organizations/" + org.id,
                  { ...v, active: status === "Active" },
                  "PATCH",
                )
              }
            />
          </details>
        )}
      </>
    );
  return (
    <>
      <ul>
        {data.map((r: Row) => (
          <li key={r.id}>
            {r.username} · {r.role}
          </li>
        ))}
      </ul>
      {manage && (
        <>
          <Editor
            fields={["username*", ["role", ["recruiter", "reviewer", "admin"]]]}
            label="Save membership"
            save={(v) => write(path, v)}
          />
          <Editor
            fields={["username*"]}
            label="Remove member"
            save={async (v) => {
              if (confirm("Remove this team member?"))
                await write(path, v, "DELETE");
            }}
          />
        </>
      )}
    </>
  );
}
function Notes({ id, rev, write }: { id: number; rev: number; write: Writer }) {
  const path = "applications/" + id + "/notes",
    { data, error } = useData(path, rev);
  return (
    <details>
      <summary>Private reviewer notes</summary>
      {error ||
        data?.map((n: Row) => (
          <p key={n.created}>
            {n.author} · {n.text}
          </p>
        ))}
      <Editor
        fields={[["text*", "textarea"]]}
        save={(v) => write(path, v)}
        label="Add private note"
      />
    </details>
  );
}

function CandidateDetails({ id, rev }: { id: number; rev: number }) {
  const { data, error } = useData(
    "applications/" + id + "/candidate_profile",
    rev,
  );
  return (
    <details>
      <summary>Candidate profile</summary>
      {error ||
        (!data ? (
          "Loading…"
        ) : (
          <>
            <p>{data.headline || "No headline provided"}</p>
            <p>{data.summary}</p>
            <p>
              {[data.location, data.email, data.phone]
                .filter(Boolean)
                .join(" · ")}
            </p>
            <ul>
              {data.entries?.map((entry: Row) => (
                <li key={entry.id}>
                  {entry.title} · {entry.kind} {entry.institution}
                </li>
              ))}
            </ul>
          </>
        ))}
    </details>
  );
}
