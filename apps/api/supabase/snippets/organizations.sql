SET search_path = nsrlm, extensions;


CREATE TABLE nsrlm.clfs (
    id          uuid        NOT NULL DEFAULT gen_random_uuid(),
    block_id    uuid        NOT NULL,
    name        text        NOT NULL,
    nrlm_code   text,                                             
    is_active   boolean     NOT NULL DEFAULT true,
    created_at  timestamptz NOT NULL DEFAULT now(),
    updated_at  timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_clfs PRIMARY KEY (id),
    CONSTRAINT fk_clfs_block FOREIGN KEY (block_id)
        REFERENCES nsrlm.blocks (id) ON DELETE RESTRICT,
    CONSTRAINT uq_clfs_id_block UNIQUE (id, block_id),
    CONSTRAINT uq_clfs_nrlm_code UNIQUE (nrlm_code),
    CONSTRAINT chk_clfs_name CHECK (btrim(name) <> '')
);
CREATE UNIQUE INDEX ux_clfs_block_name ON nsrlm.clfs (block_id, lower(name));             

CREATE TRIGGER trg_clfs_updated_at
    BEFORE UPDATE ON nsrlm.clfs
    FOR EACH ROW EXECUTE FUNCTION nsrlm.fn_set_updated_at();


CREATE TABLE nsrlm.vos (
    id          uuid        NOT NULL DEFAULT gen_random_uuid(),
    clf_id      uuid        NOT NULL,
    block_id    uuid        NOT NULL,                            
    name        text        NOT NULL,
    nrlm_code   text,                                             
    is_active   boolean     NOT NULL DEFAULT true,
    created_at  timestamptz NOT NULL DEFAULT now(),
    updated_at  timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_vos PRIMARY KEY (id),
    CONSTRAINT fk_vos_clf_block FOREIGN KEY (clf_id, block_id)
        REFERENCES nsrlm.clfs (id, block_id) ON UPDATE RESTRICT ON DELETE RESTRICT,  
    CONSTRAINT uq_vos_id_clf UNIQUE (id, clf_id),
    CONSTRAINT uq_vos_id_block UNIQUE (id, block_id),
    CONSTRAINT uq_vos_nrlm_code UNIQUE (nrlm_code),
    CONSTRAINT chk_vos_name CHECK (btrim(name) <> '')
);
CREATE INDEX ix_vos_clf ON nsrlm.vos (clf_id);
CREATE UNIQUE INDEX ux_vos_block_name ON nsrlm.vos (block_id, lower(name));               

CREATE TRIGGER trg_vos_updated_at
    BEFORE UPDATE ON nsrlm.vos
    FOR EACH ROW EXECUTE FUNCTION nsrlm.fn_set_updated_at();


CREATE TABLE nsrlm.vo_villages (
    id          uuid        NOT NULL DEFAULT gen_random_uuid(),
    vo_id       uuid        NOT NULL,
    village_id  uuid        NOT NULL,
    block_id    uuid        NOT NULL,                              
    created_at  timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_vo_villages PRIMARY KEY (id),
    CONSTRAINT uq_vo_villages_vo_village UNIQUE (vo_id, village_id),   
    CONSTRAINT fk_vo_villages_vo_block FOREIGN KEY (vo_id, block_id)
        REFERENCES nsrlm.vos (id, block_id) ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT fk_vo_villages_village_block FOREIGN KEY (village_id, block_id)
        REFERENCES nsrlm.villages (id, block_id) ON UPDATE RESTRICT ON DELETE RESTRICT
);
CREATE INDEX ix_vo_villages_village ON nsrlm.vo_villages (village_id);


CREATE TABLE nsrlm.shgs (
    id          uuid        NOT NULL DEFAULT gen_random_uuid(),
    vo_id       uuid        NOT NULL,
    village_id  uuid        NOT NULL,
    name        text        NOT NULL,
    nrlm_code   text,                                              
    is_active   boolean     NOT NULL DEFAULT true,
    created_at  timestamptz NOT NULL DEFAULT now(),
    updated_at  timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_shgs PRIMARY KEY (id),
    CONSTRAINT fk_shgs_vo_village FOREIGN KEY (vo_id, village_id)
        REFERENCES nsrlm.vo_villages (vo_id, village_id) ON UPDATE RESTRICT ON DELETE RESTRICT,  
    CONSTRAINT uq_shgs_id_vo_village UNIQUE (id, vo_id, village_id),
    CONSTRAINT uq_shgs_nrlm_code UNIQUE (nrlm_code),
    CONSTRAINT chk_shgs_name CHECK (btrim(name) <> '')
);
CREATE INDEX ix_shgs_vo ON nsrlm.shgs (vo_id);
CREATE UNIQUE INDEX ux_shgs_village_name ON nsrlm.shgs (village_id, lower(name));        

CREATE TRIGGER trg_shgs_updated_at
    BEFORE UPDATE ON nsrlm.shgs
    FOR EACH ROW EXECUTE FUNCTION nsrlm.fn_set_updated_at();
