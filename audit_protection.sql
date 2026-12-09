
-- Prevent modification of existing audit records
CREATE OR REPLACE FUNCTION prevent_audit_modification()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION 'Audit records are immutable';
END;
$$ LANGUAGE plpgsql;

-- Reject UPDATE operations
DROP TRIGGER IF EXISTS audit_no_update ON audit_logs;

CREATE TRIGGER audit_no_update
BEFORE UPDATE ON audit_logs
FOR EACH ROW
EXECUTE FUNCTION prevent_audit_modification();

-- Reject DELETE operations
DROP TRIGGER IF EXISTS audit_no_delete ON audit_logs;

CREATE TRIGGER audit_no_delete
BEFORE DELETE ON audit_logs
FOR EACH ROW
EXECUTE FUNCTION prevent_audit_modification();
