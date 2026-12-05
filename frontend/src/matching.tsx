import React, { useEffect, useState } from "react";
import { api } from "./api";

type Job = {
  id: number;
  title: string;
  company: string;
  status: string;
  my_role: string;
};
type Run = {
  id: number;
  status: string;
  total: number;
  error: string;
  created: string;
  configuration: Record<string, unknown>;
};
type Result = {
  id: number;
  application: number;
  revision: number;
  version: number;
  resume_number: number;
  candidate: string;
  rank: number | null;
  score: number | null;
  error: string;
};
type Page<T> = {
  results: T[];
  next: string | null;
  previous: string | null;
  count: number;
};

export function Matching({ jobs }: { jobs: Job[] }) {
  const [jobId, select] = useState("");
  const job = jobs.find((j) => String(j.id) === jobId);
  return (
    <>
      <label>
        Vacancy
        <select value={jobId} onChange={(e) => select(e.target.value)}>
          <option value="">Select a vacancy</option>
          {jobs
            .filter((j) => j.status !== "draft")
            .map((j) => (
              <option key={j.id} value={j.id}>
                {j.company} · {j.title}
              </option>
            ))}
        </select>
      </label>
      {job && <History key={job.id} job={job} />}
    </>
  );
}

function History({ job }: { job: Job }) {
  const [history, H] = useState<Page<Run>>(),
    [page, P] = useState(1),
    [selected, S] = useState<Run>();
  const [error, E] = useState(""),
    [busy, B] = useState(false),
    [revision, R] = useState(0),
    [profile, F] = useState("general-it");
  useEffect(() => {
    let active = true;
    H(undefined);
    api("matching-runs?job=" + job.id + "&page=" + page)
      .then((data) => {
        if (active) {
          H(data);
          S((old) => old ?? data.results[0]);
        }
      })
      .catch((e) => {
        if (active) E(e.message);
      });
    return () => {
      active = false;
    };
  }, [job.id, page, revision]);
  useEffect(() => {
    if (!selected || !["queued", "running"].includes(selected.status)) return;
    let active = true;
    const timer = setInterval(
      () =>
        api("matching-runs/" + selected.id)
          .then((r) => {
            if (active) {
              S(r);
              if (["completed", "failed"].includes(r.status)) R((v) => v + 1);
            }
          })
          .catch((e) => {
            if (active) E(e.message);
          }),
      1000,
    );
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, [selected?.id, selected?.status]);
  async function start() {
    B(true);
    E("");
    try {
      const run = await api("matching-runs", { job: job.id, profile });
      S(run);
      P(1);
      R((v) => v + 1);
    } catch (e) {
      E((e as Error).message);
    } finally {
      B(false);
    }
  }
  return (
    <>
      <h3>Baseline TF-IDF relevance</h3>
      <p>
        Scores measure weighted term overlap between the submitted resume and
        the job revision at application time. Hiring decisions remain with the
        recruiter.
      </p>
      {job.my_role !== "reviewer" && job.status === "published" && (
        <div className="tools">
          <label>
            Weighting profile
            <select value={profile} onChange={(e) => F(e.target.value)}>
              <option value="general-it">General IT</option>
              <option value="uniform">Uniform weights</option>
            </select>
          </label>
          <button
            disabled={
              busy ||
              selected?.status === "queued" ||
              selected?.status === "running"
            }
            onClick={start}
          >
            Run matching
          </button>
        </div>
      )}
      {error && <p role="alert">{error}</p>}
      {!history ? (
        <p>Loading run history…</p>
      ) : history.count === 0 ? (
        <p>No matching runs yet.</p>
      ) : (
        <>
          <label>
            Run history
            <select
              value={selected?.id ?? ""}
              onChange={(e) =>
                S(history.results.find((r) => r.id === Number(e.target.value)))
              }
            >
              {history.results.map((r) => (
                <option key={r.id} value={r.id}>
                  Run {r.id} · {new Date(r.created).toLocaleString()}
                </option>
              ))}
            </select>
          </label>
          {(history.next || history.previous) && (
            <footer>
              <button
                disabled={!history.previous}
                onClick={() => {
                  S(undefined);
                  P(page - 1);
                }}
              >
                Earlier page
              </button>
              <button
                disabled={!history.next}
                onClick={() => {
                  S(undefined);
                  P(page + 1);
                }}
              >
                More runs
              </button>
            </footer>
          )}
        </>
      )}
      {selected && (
        <article>
          <p role="status">
            Run {selected.id} · {selected.status} · {selected.total} applicants
          </p>
          <details>
            <summary>Algorithm configuration</summary>
            <pre>{JSON.stringify(selected.configuration, null, 2)}</pre>
          </details>
          {selected.error && <p role="alert">{selected.error}</p>}
          {selected.status === "completed" && (
            <Rankings key={selected.id} run={selected.id} />
          )}
        </article>
      )}
    </>
  );
}

function Rankings({ run }: { run: number }) {
  const [page, P] = useState(1),
    [search, S] = useState(""),
    [state, F] = useState(""),
    [order, O] = useState("rank"),
    [limit, L] = useState("12");
  const [data, D] = useState<Page<Result>>(),
    [error, E] = useState(""),
    [detail, A] = useState<{
      headline?: string;
      summary?: string;
      username: string;
    }>();
  const params = new URLSearchParams({
    run: String(run),
    page: String(page),
    search,
    state,
    ordering: order,
    limit,
  }).toString();
  useEffect(() => {
    let active = true;
    D(undefined);
    E("");
    A(undefined);
    api("matching-results?" + params)
      .then((d) => {
        if (active) D(d);
      })
      .catch((e) => {
        if (active) E(e.message);
      });
    return () => {
      active = false;
    };
  }, [params]);
  return (
    <>
      <div className="tools">
        <label>
          Find applicant
          <input
            value={search}
            onChange={(e) => {
              S(e.target.value);
              P(1);
            }}
          />
        </label>
        <label>
          Result status
          <select
            value={state}
            onChange={(e) => {
              F(e.target.value);
              P(1);
            }}
          >
            <option value="">All</option>
            <option value="scored">Scored</option>
            <option value="review">Needs review</option>
          </select>
        </label>
        <label>
          Score order
          <select
            value={order}
            onChange={(e) => {
              O(e.target.value);
              P(1);
            }}
          >
            <option value="rank">Highest first</option>
            <option value="-rank">Lowest first</option>
          </select>
        </label>
        <label>
          Rows per page
          <select
            value={limit}
            onChange={(e) => {
              L(e.target.value);
              P(1);
            }}
          >
            {[5, 12, 25, 50].map((n) => (
              <option key={n}>{n}</option>
            ))}
          </select>
        </label>
      </div>
      {error ? (
        <p role="alert">{error}</p>
      ) : !data ? (
        <p>Loading rankings…</p>
      ) : !data.count ? (
        <p>No matching applicants.</p>
      ) : (
        <>
          <div style={{ overflowX: "auto" }}>
            <table className="rankings">
              <thead>
                <tr>
                  {[
                    "Rank",
                    "Applicant",
                    "Similarity",
                    "Job revision",
                    "Submitted resume",
                    "Status",
                  ].map((c) => (
                    <th key={c}>{c}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {data.results.map((r) => (
                  <tr key={r.id}>
                    <td>{r.rank ?? "—"}</td>
                    <td>
                      <button
                        className="link"
                        onClick={() =>
                          api(
                            "applications/" +
                              r.application +
                              "/candidate_profile",
                          )
                            .then((p) => A({ ...p, username: r.candidate }))
                            .catch((e) => E(e.message))
                        }
                      >
                        {r.candidate}
                      </button>
                    </td>
                    <td>{r.score?.toFixed(4) ?? "—"}</td>
                    <td>{r.revision}</td>
                    <td>
                      <a href={"/api/v1/versions/" + r.version + "/download/"}>
                        Version {r.resume_number}
                      </a>
                    </td>
                    <td>{r.error || "Scored"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <footer>
            <span>
              {data.count} results · Page {page}
            </span>
            <button disabled={!data.previous} onClick={() => P(page - 1)}>
              Previous
            </button>
            <button disabled={!data.next} onClick={() => P(page + 1)}>
              Next
            </button>
          </footer>
        </>
      )}
      {detail && (
        <article>
          <h3>{detail.username}</h3>
          <p>{detail.headline || "No headline provided."}</p>
          <p>{detail.summary}</p>
          <button onClick={() => A(undefined)}>Close profile</button>
        </article>
      )}
    </>
  );
}
