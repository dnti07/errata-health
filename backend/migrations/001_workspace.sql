CREATE TABLE identities (
    role TEXT PRIMARY KEY CHECK(role IN ('patient','clinician','laboratory','governance')),
    secret_hash TEXT
);
CREATE TABLE sessions (
    token_hash TEXT PRIMARY KEY, role TEXT NOT NULL REFERENCES identities,
    csrf TEXT NOT NULL, expires_at INTEGER NOT NULL, mode TEXT NOT NULL
);
CREATE INDEX sessions_expiry ON sessions(expires_at);
CREATE TABLE settings (
    key TEXT PRIMARY KEY CHECK(key IN ('consent','assistance')),
    enabled INTEGER NOT NULL CHECK(enabled IN (0,1))
);
CREATE TABLE notes (
    id TEXT PRIMARY KEY, title TEXT NOT NULL,
    state TEXT NOT NULL CHECK(state IN ('draft','signed')),
    version INTEGER NOT NULL CHECK(version>0),
    turns TEXT NOT NULL CHECK(json_valid(turns)),
    claims TEXT NOT NULL CHECK(json_valid(claims)),
    decisions TEXT NOT NULL CHECK(json_valid(decisions)),
    summary TEXT NOT NULL CHECK(json_valid(summary)),
    signed_at TEXT, signature TEXT, model TEXT NOT NULL,
    signed_by TEXT REFERENCES identities,
    CHECK ((state='draft' AND signed_at IS NULL AND signed_by IS NULL AND signature IS NULL)
        OR (state='signed' AND signed_at IS NOT NULL AND signed_by='clinician' AND signature IS NOT NULL))
);
CREATE TABLE revisions (
    note_id TEXT NOT NULL REFERENCES notes, version INTEGER NOT NULL,
    payload TEXT NOT NULL CHECK(json_valid(payload)), created_at TEXT NOT NULL,
    PRIMARY KEY(note_id,version)
);
CREATE TRIGGER lock_signed BEFORE UPDATE ON notes WHEN OLD.state='signed'
BEGIN SELECT RAISE(ABORT,'Signed record is frozen'); END;
CREATE TRIGGER lock_signed_delete BEFORE DELETE ON notes WHEN OLD.state='signed'
BEGIN SELECT RAISE(ABORT,'Signed record is frozen'); END;
CREATE TRIGGER no_rewrite BEFORE UPDATE ON revisions
BEGIN SELECT RAISE(ABORT,'Preserve revisions'); END;
CREATE TRIGGER no_revision_delete BEFORE DELETE ON revisions
BEGIN SELECT RAISE(ABORT,'Preserve revisions'); END;
CREATE TABLE requests (
    id INTEGER PRIMARY KEY,
    case_id TEXT NOT NULL REFERENCES notes, claim_id INTEGER NOT NULL CHECK(claim_id>=1),
    reason TEXT NOT NULL, created_at TEXT NOT NULL,
    reply TEXT, resolved_at TEXT,
    CHECK ((reply IS NULL)=(resolved_at IS NULL))
);
CREATE UNIQUE INDEX open_request ON requests(case_id,claim_id) WHERE reply IS NULL;
CREATE TRIGGER preserve_reply BEFORE UPDATE ON requests WHEN OLD.reply IS NOT NULL
BEGIN SELECT RAISE(ABORT,'Append a new request instead'); END;
CREATE TABLE results (
    id TEXT PRIMARY KEY, name TEXT NOT NULL, status TEXT NOT NULL
      CHECK(status IN ('ordered','received','verified','released')),
    version INTEGER NOT NULL CHECK(version>0), value TEXT NOT NULL,
    unit TEXT NOT NULL, reference TEXT NOT NULL,
    urgent INTEGER NOT NULL CHECK(urgent IN (0,1)),
    acknowledged INTEGER NOT NULL CHECK(acknowledged IN (0,1)),
    CHECK(urgent=0 OR status<>'released' OR acknowledged=1)
);
CREATE TABLE result_events (
    id INTEGER PRIMARY KEY, result_id TEXT NOT NULL REFERENCES results,
    status TEXT NOT NULL, actor TEXT NOT NULL, at TEXT NOT NULL, UNIQUE(result_id,status)
);
CREATE TABLE audit (
    id INTEGER PRIMARY KEY, actor TEXT NOT NULL, action TEXT NOT NULL,
    target TEXT NOT NULL, at TEXT NOT NULL, previous TEXT NOT NULL, digest TEXT NOT NULL
);
CREATE TRIGGER no_audit_update BEFORE UPDATE ON audit
BEGIN SELECT RAISE(ABORT,'Append only'); END;
CREATE TRIGGER no_audit_delete BEFORE DELETE ON audit
BEGIN SELECT RAISE(ABORT,'Append only'); END;

