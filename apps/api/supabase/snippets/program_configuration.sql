SET search_path = nsrlm, extensions;


CREATE TABLE nsrlm.cadre_roles (
    id                   uuid        NOT NULL DEFAULT gen_random_uuid(),
    thematic_id          uuid        NOT NULL,
    name                 text        NOT NULL,
    abbreviation         text        NOT NULL,
    description          text,                                      -- optional
    display_order        integer     NOT NULL,
    is_active            boolean     NOT NULL DEFAULT true,         -- false: hidden from new selection only
    created_by_staff_id  uuid        NOT NULL,
    created_at           timestamptz NOT NULL DEFAULT now(),
    updated_at           timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_cadre_roles PRIMARY KEY (id),
    CONSTRAINT fk_cadre_roles_thematic FOREIGN KEY (thematic_id)
        REFERENCES nsrlm.thematics (id) ON DELETE RESTRICT,
    CONSTRAINT fk_cadre_roles_created_by FOREIGN KEY (created_by_staff_id)
        REFERENCES nsrlm.staff_users (id) ON DELETE RESTRICT,
    CONSTRAINT uq_cadre_roles_id_thematic UNIQUE (id, thematic_id),   -- composite-FK target
    CONSTRAINT chk_cadre_roles_name CHECK (btrim(name) <> ''),
    CONSTRAINT chk_cadre_roles_abbreviation CHECK (btrim(abbreviation) <> ''),
    CONSTRAINT chk_cadre_roles_description CHECK (description IS NULL OR btrim(description) <> '')
);
CREATE UNIQUE INDEX ux_cadre_roles_thematic_name ON nsrlm.cadre_roles (thematic_id, lower(name));  
CREATE UNIQUE INDEX ux_cadre_roles_abbreviation ON nsrlm.cadre_roles (lower(abbreviation));         

CREATE TRIGGER trg_cadre_roles_updated_at
    BEFORE UPDATE ON nsrlm.cadre_roles
    FOR EACH ROW EXECUTE FUNCTION nsrlm.fn_set_updated_at();


CREATE TABLE nsrlm.tasks (
    id                   uuid          NOT NULL DEFAULT gen_random_uuid(),
    thematic_id          uuid          NOT NULL,
    name                 text          NOT NULL,
    description          text,                                      -- optional
    unit                 text          NOT NULL,
    rate                 numeric(10,2) NOT NULL,
    requires_photo       boolean       NOT NULL DEFAULT false,
    requires_gps         boolean       NOT NULL DEFAULT false,
    display_order        integer       NOT NULL,
    is_active            boolean       NOT NULL DEFAULT true,
    created_by_staff_id  uuid          NOT NULL,
    created_at           timestamptz   NOT NULL DEFAULT now(),
    updated_at           timestamptz   NOT NULL DEFAULT now(),
    CONSTRAINT pk_tasks PRIMARY KEY (id),
    CONSTRAINT fk_tasks_thematic FOREIGN KEY (thematic_id)
        REFERENCES nsrlm.thematics (id) ON DELETE RESTRICT,
    CONSTRAINT fk_tasks_created_by FOREIGN KEY (created_by_staff_id)
        REFERENCES nsrlm.staff_users (id) ON DELETE RESTRICT,
    CONSTRAINT uq_tasks_id_thematic UNIQUE (id, thematic_id),
    CONSTRAINT chk_tasks_name CHECK (btrim(name) <> ''),
    CONSTRAINT chk_tasks_description CHECK (description IS NULL OR btrim(description) <> ''),
    CONSTRAINT chk_tasks_unit CHECK (btrim(unit) <> ''),
    CONSTRAINT chk_tasks_rate CHECK (rate >= 0),
    CONSTRAINT chk_tasks_gps_implies_photo CHECK (NOT requires_gps OR requires_photo)   
);
CREATE UNIQUE INDEX ux_tasks_thematic_name ON nsrlm.tasks (thematic_id, lower(name));     

CREATE TRIGGER trg_tasks_updated_at
    BEFORE UPDATE ON nsrlm.tasks
    FOR EACH ROW EXECUTE FUNCTION nsrlm.fn_set_updated_at();


CREATE TABLE nsrlm.task_role_assignments (
    id                   uuid        NOT NULL DEFAULT gen_random_uuid(),
    task_id              uuid        NOT NULL,
    role_id              uuid        NOT NULL,
    thematic_id          uuid        NOT NULL,                      -- forces task and role to share a thematic
    effective_from       date        NOT NULL,
    effective_to         date,                                      -- NULL = open-ended 
    created_by_staff_id  uuid        NOT NULL,
    ended_by_staff_id    uuid,
    ended_at             timestamptz,
    created_at           timestamptz NOT NULL DEFAULT now(),
    updated_at           timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_task_role_assignments PRIMARY KEY (id),
    CONSTRAINT fk_tra_task_thematic FOREIGN KEY (task_id, thematic_id)
        REFERENCES nsrlm.tasks (id, thematic_id) ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT fk_tra_role_thematic FOREIGN KEY (role_id, thematic_id)
        REFERENCES nsrlm.cadre_roles (id, thematic_id) ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT fk_tra_created_by FOREIGN KEY (created_by_staff_id)
        REFERENCES nsrlm.staff_users (id) ON DELETE RESTRICT,
    CONSTRAINT fk_tra_ended_by FOREIGN KEY (ended_by_staff_id)
        REFERENCES nsrlm.staff_users (id) ON DELETE RESTRICT,
    CONSTRAINT uq_tra_id_task UNIQUE (id, task_id),
    CONSTRAINT chk_tra_period CHECK (effective_to IS NULL OR effective_to >= effective_from),
    CONSTRAINT ex_tra_no_overlap EXCLUDE USING gist (                                       
        task_id WITH =,
        role_id WITH =,
        daterange(effective_from, effective_to, '[]') WITH &&
    )
);
CREATE INDEX ix_tra_role_period ON nsrlm.task_role_assignments (role_id, effective_from, effective_to);

CREATE TRIGGER trg_task_role_assignments_updated_at
    BEFORE UPDATE ON nsrlm.task_role_assignments
    FOR EACH ROW EXECUTE FUNCTION nsrlm.fn_set_updated_at();
