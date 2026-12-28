SET search_path = nsrlm, extensions;


CREATE TABLE nsrlm.thematics (
    id                   uuid        NOT NULL DEFAULT gen_random_uuid(),
    name                 text        NOT NULL,
    code                 text        NOT NULL,                      
    description          text,                                      
    display_order        integer     NOT NULL DEFAULT 0,
    is_active            boolean     NOT NULL DEFAULT true,                              
    created_at           timestamptz NOT NULL DEFAULT now(),
    updated_at           timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_thematics PRIMARY KEY (id),
    CONSTRAINT chk_thematics_name CHECK (btrim(name) <> ''),
    CONSTRAINT chk_thematics_code CHECK (btrim(code) <> ''),
    CONSTRAINT chk_thematics_description CHECK (description IS NULL OR btrim(description) <> '')
);
CREATE UNIQUE INDEX ux_thematics_name ON nsrlm.thematics (lower(name));
CREATE UNIQUE INDEX ux_thematics_code ON nsrlm.thematics (lower(code));

CREATE TRIGGER trg_thematics_updated_at
    BEFORE UPDATE ON nsrlm.thematics
    FOR EACH ROW EXECUTE FUNCTION nsrlm.fn_set_updated_at();


CREATE TYPE staff_role AS ENUM ('clf_manager', 'area_coordinator', 'block_admin', 'state_project_manager', 'state_admin');
CREATE TYPE staff_account_status AS ENUM ('active', 'inactive');

CREATE TABLE nsrlm.staff_users (
    id                       uuid        NOT NULL DEFAULT gen_random_uuid(),
    auth_user_id             uuid        NOT NULL,                  -- Supabase Auth user (JWT sub); fixed. No FK by design
    phone                    text        NOT NULL,                  -- fixed
    full_name                text,                                  
    role                     staff_role  NOT NULL,                  
    block_id                 uuid,                                  
    clf_id                   uuid,                                  
    thematic_id              uuid,                                
    account_status           staff_account_status NOT NULL,
    created_by_staff_id      uuid,
    deactivated_at           timestamptz,
    deactivated_by_staff_id  uuid,
    deactivation_reason      text,
    auth_user_retired_at     timestamptz,                           -- Supabase user deleted after deactivation
    created_at               timestamptz NOT NULL DEFAULT now(),
    updated_at               timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_staff_users PRIMARY KEY (id),
    CONSTRAINT uq_staff_users_auth_user UNIQUE (auth_user_id),                                  
    CONSTRAINT chk_staff_users_retired CHECK (auth_user_retired_at IS NULL OR account_status = 'inactive'),
    CONSTRAINT chk_staff_users_phone CHECK (phone ~ '^\+[1-9][0-9]{7,14}$'),
    CONSTRAINT chk_staff_users_full_name CHECK (full_name IS NULL OR btrim(full_name) <> ''),
    CONSTRAINT fk_staff_users_block FOREIGN KEY (block_id)
        REFERENCES nsrlm.blocks (id) ON DELETE RESTRICT,
    CONSTRAINT fk_staff_users_clf_block FOREIGN KEY (clf_id, block_id)
        REFERENCES nsrlm.clfs (id, block_id) ON UPDATE RESTRICT ON DELETE RESTRICT,           
    CONSTRAINT fk_staff_users_thematic FOREIGN KEY (thematic_id)
        REFERENCES nsrlm.thematics (id) ON DELETE RESTRICT,
    CONSTRAINT fk_staff_users_created_by FOREIGN KEY (created_by_staff_id)
        REFERENCES nsrlm.staff_users (id) ON DELETE RESTRICT,
    CONSTRAINT fk_staff_users_deactivated_by FOREIGN KEY (deactivated_by_staff_id)
        REFERENCES nsrlm.staff_users (id) ON DELETE RESTRICT,
    CONSTRAINT chk_staff_scope_by_role CHECK (                                                 
           (role = 'clf_manager'           AND clf_id IS NOT NULL AND block_id IS NOT NULL AND thematic_id IS NULL)
        OR (role = 'area_coordinator'      AND clf_id IS NULL     AND block_id IS NOT NULL AND thematic_id IS NOT NULL)
        OR (role = 'block_admin'           AND clf_id IS NULL     AND block_id IS NOT NULL AND thematic_id IS NULL)
        OR (role = 'state_project_manager' AND clf_id IS NULL     AND block_id IS NULL     AND thematic_id IS NOT NULL)
        OR (role = 'state_admin'           AND clf_id IS NULL     AND block_id IS NULL     AND thematic_id IS NULL)
    ),
    CONSTRAINT chk_staff_users_creator CHECK ((role = 'state_admin') = (created_by_staff_id IS NULL)), 
    CONSTRAINT chk_staff_users_deactivation CHECK ((account_status = 'inactive') = (deactivated_at IS NOT NULL))
);

-- One active account per phone
CREATE UNIQUE INDEX ux_staff_users_phone_active ON nsrlm.staff_users (phone) WHERE account_status = 'active';
CREATE INDEX ix_staff_users_phone ON nsrlm.staff_users (phone);

-- One active holder per scope
CREATE UNIQUE INDEX ux_staff_clf_manager_active ON nsrlm.staff_users (clf_id)
    WHERE role = 'clf_manager' AND account_status = 'active';
CREATE UNIQUE INDEX ux_staff_ac_active ON nsrlm.staff_users (block_id, thematic_id)
    WHERE role = 'area_coordinator' AND account_status = 'active';
CREATE UNIQUE INDEX ux_staff_spm_active ON nsrlm.staff_users (thematic_id)
    WHERE role = 'state_project_manager' AND account_status = 'active';
CREATE UNIQUE INDEX ux_staff_block_admin_active ON nsrlm.staff_users (block_id)
    WHERE role = 'block_admin' AND account_status = 'active';
CREATE UNIQUE INDEX ux_staff_state_admin_active ON nsrlm.staff_users (role)
    WHERE role = 'state_admin' AND account_status = 'active';

CREATE INDEX ix_staff_users_block_role ON nsrlm.staff_users (block_id, role);
CREATE INDEX ix_staff_users_pending_retirement ON nsrlm.staff_users (deactivated_at)
    WHERE account_status = 'inactive' AND auth_user_retired_at IS NULL;                      

CREATE TRIGGER trg_staff_users_updated_at
    BEFORE UPDATE ON nsrlm.staff_users
    FOR EACH ROW EXECUTE FUNCTION nsrlm.fn_set_updated_at();


CREATE OR REPLACE FUNCTION nsrlm.fn_is_active_staff(p_staff_id uuid, p_role staff_role, p_block_id uuid DEFAULT NULL)
RETURNS boolean
LANGUAGE sql
VOLATILE
SET search_path = ''
AS $$
    SELECT EXISTS (
        SELECT 1
        FROM nsrlm.staff_users s
        WHERE s.id = p_staff_id
          AND s.role = p_role
          AND s.account_status = 'active'
          AND (p_block_id IS NULL OR s.block_id = p_block_id)
    );
$$;
