SET search_path = nsrlm, extensions;


CREATE OR REPLACE FUNCTION nsrlm.fn_set_updated_at()
RETURNS trigger
LANGUAGE plpgsql
SET search_path = ''
AS $$
BEGIN
    NEW.updated_at := now();
    RETURN NEW;
END;
$$;