SET search_path = nsrlm, extensions;


CREATE TABLE nsrlm.districts (
    id          uuid        NOT NULL DEFAULT gen_random_uuid(),
    name        text        NOT NULL,
    lgd_code    text,                                              
    is_active   boolean     NOT NULL DEFAULT true,
    created_at  timestamptz NOT NULL DEFAULT now(),
    updated_at  timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_districts PRIMARY KEY (id),
    CONSTRAINT uq_districts_lgd_code UNIQUE (lgd_code),
    CONSTRAINT chk_districts_name CHECK (btrim(name) <> '')
);
CREATE UNIQUE INDEX ux_districts_name ON nsrlm.districts (lower(name));    

CREATE TRIGGER trg_districts_updated_at
    BEFORE UPDATE ON nsrlm.districts
    FOR EACH ROW EXECUTE FUNCTION nsrlm.fn_set_updated_at();


CREATE TABLE nsrlm.blocks (
    id          uuid        NOT NULL DEFAULT gen_random_uuid(),
    district_id uuid        NOT NULL,
    name        text        NOT NULL,
    lgd_code    text,                                               
    is_active   boolean     NOT NULL DEFAULT true,
    created_at  timestamptz NOT NULL DEFAULT now(),
    updated_at  timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_blocks PRIMARY KEY (id),
    CONSTRAINT fk_blocks_district FOREIGN KEY (district_id)
        REFERENCES nsrlm.districts (id) ON DELETE RESTRICT,
    CONSTRAINT uq_blocks_id_district UNIQUE (id, district_id),      
    CONSTRAINT uq_blocks_lgd_code UNIQUE (lgd_code),
    CONSTRAINT chk_blocks_name CHECK (btrim(name) <> '')
);
CREATE UNIQUE INDEX ux_blocks_district_name ON nsrlm.blocks (district_id, lower(name));  

CREATE TRIGGER trg_blocks_updated_at
    BEFORE UPDATE ON nsrlm.blocks
    FOR EACH ROW EXECUTE FUNCTION nsrlm.fn_set_updated_at();


CREATE TABLE nsrlm.gram_panchayats (
    id          uuid        NOT NULL DEFAULT gen_random_uuid(),
    name        text        NOT NULL,
    lgd_code    text,                                               
    is_active   boolean     NOT NULL DEFAULT true,
    created_at  timestamptz NOT NULL DEFAULT now(),
    updated_at  timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_gram_panchayats PRIMARY KEY (id),
    CONSTRAINT uq_gram_panchayats_lgd_code UNIQUE (lgd_code),
    CONSTRAINT chk_gram_panchayats_name CHECK (btrim(name) <> '')
);

CREATE TRIGGER trg_gram_panchayats_updated_at
    BEFORE UPDATE ON nsrlm.gram_panchayats
    FOR EACH ROW EXECUTE FUNCTION nsrlm.fn_set_updated_at();


CREATE TABLE nsrlm.villages (
    id                 uuid        NOT NULL DEFAULT gen_random_uuid(),
    block_id           uuid        NOT NULL,
    gram_panchayat_id  uuid        NOT NULL,
    name               text        NOT NULL,
    lgd_code           text,                                        
    is_active          boolean     NOT NULL DEFAULT true,
    created_at         timestamptz NOT NULL DEFAULT now(),
    updated_at         timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_villages PRIMARY KEY (id),
    CONSTRAINT fk_villages_block FOREIGN KEY (block_id)
        REFERENCES nsrlm.blocks (id) ON DELETE RESTRICT,
    CONSTRAINT fk_villages_gram_panchayat FOREIGN KEY (gram_panchayat_id)
        REFERENCES nsrlm.gram_panchayats (id) ON DELETE RESTRICT,
    CONSTRAINT uq_villages_gram_panchayat UNIQUE (gram_panchayat_id),   
    CONSTRAINT uq_villages_id_block UNIQUE (id, block_id),
    CONSTRAINT uq_villages_lgd_code UNIQUE (lgd_code),
    CONSTRAINT chk_villages_name CHECK (btrim(name) <> '')
);
CREATE UNIQUE INDEX ux_villages_block_name ON nsrlm.villages (block_id, lower(name));     

CREATE TRIGGER trg_villages_updated_at
    BEFORE UPDATE ON nsrlm.villages
    FOR EACH ROW EXECUTE FUNCTION nsrlm.fn_set_updated_at();
