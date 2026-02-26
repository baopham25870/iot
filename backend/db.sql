-- =====================================================
-- CLEAN START
-- =====================================================
DROP SCHEMA IF EXISTS public CASCADE;
CREATE SCHEMA public;
SET search_path TO public;

-- =====================================================
-- ENUM DEFINITIONS (FINAL – NO EXTRA)
-- =====================================================

-- Asset chỉ có Box và Camera
CREATE TYPE asset_category_enum AS ENUM (
  'box',
  'camera'
);

-- Model chỉ có LPR / TF / PTZ
CREATE TYPE asset_model_enum AS ENUM (
  'lpr',
  'tf',
  'ptz'
);

-- Trạng thái asset
CREATE TYPE asset_status_enum AS ENUM (
  'active',
  'inactive',
  'broken',
  'under_warranty'
);

-- Role
CREATE TYPE project_role_enum AS ENUM (
  'global_admin',
  'project_admin',
  'user'
);

-- Trạng thái bảo hành
CREATE TYPE warranty_status_enum AS ENUM (
  'open',
  'in_progress',
  'closed',
  'rejected'
);

-- Quan hệ asset
-- manage  = Box quản lý Camera (nghiệp vụ)
-- connect = kết nối kỹ thuật / hạ tầng
CREATE TYPE asset_relation_enum AS ENUM (
  'manage',
  'connect'
);

-- =====================================================
-- USERS
-- =====================================================

CREATE TABLE users (
  id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  username      VARCHAR(50) NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  full_name     VARCHAR(150),
  is_active     BOOLEAN DEFAULT TRUE,
  created_at    TIMESTAMPTZ DEFAULT now()
);

-- =====================================================
-- PROJECTS & MEMBERS
-- =====================================================

CREATE TABLE projects (
  id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  code        VARCHAR(50) NOT NULL UNIQUE,
  name        VARCHAR(150) NOT NULL,
  description TEXT,
  is_active   BOOLEAN DEFAULT TRUE,
  created_at  TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE project_members (
  project_id BIGINT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  user_id    BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  role       project_role_enum NOT NULL DEFAULT 'user',
  joined_at  TIMESTAMPTZ DEFAULT now(),
  PRIMARY KEY (project_id, user_id)
);

CREATE INDEX idx_project_members_user
  ON project_members(user_id);

-- =====================================================
-- LOCATIONS
-- =====================================================

CREATE TABLE locations (
  id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  project_id BIGINT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  code       VARCHAR(50) NOT NULL,
  name       VARCHAR(150) NOT NULL,
  address    TEXT,
  latitude   NUMERIC(10,7),
  longitude  NUMERIC(10,7),
  created_at TIMESTAMPTZ DEFAULT now(),
  deleted_at TIMESTAMPTZ
);

CREATE UNIQUE INDEX uq_locations_project_code
  ON locations(project_id, code);

-- =====================================================
-- ASSETS (BOX / CAMERA)
-- =====================================================

CREATE TABLE assets (
  id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  project_id      BIGINT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  location_id     BIGINT REFERENCES locations(id),

  asset_category  asset_category_enum NOT NULL, -- box / camera
  asset_model     asset_model_enum NOT NULL,    -- lpr / tf / ptz

  asset_code      VARCHAR(100) NOT NULL,
  asset_name      VARCHAR(150),

  -- Runtime / telemetry data
  rtsp_link       TEXT,
  img_link        TEXT,
  last_seen       TIMESTAMPTZ,

  status          asset_status_enum DEFAULT 'active',

  created_at      TIMESTAMPTZ DEFAULT now(),
  updated_at      TIMESTAMPTZ DEFAULT now(),
  deleted_at      TIMESTAMPTZ
);

CREATE UNIQUE INDEX uq_assets_project_code
  ON assets(project_id, asset_code);

CREATE INDEX idx_assets_project
  ON assets(project_id);

CREATE INDEX idx_assets_location
  ON assets(location_id);

CREATE INDEX idx_assets_status
  ON assets(status);

-- =====================================================
-- NETWORK CONFIG (BOX / CAMERA)
-- =====================================================

CREATE TABLE asset_network_configs (
  id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  asset_id   BIGINT NOT NULL REFERENCES assets(id) ON DELETE CASCADE,

  ip_address INET NOT NULL,
  netmask    INET,
  gateway    INET,

  dns        INET[],   -- multiple DNS servers
  ntp        TEXT[],   -- NTP servers

  username   TEXT,
  password   TEXT,    -- encrypt at application layer

  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now(),

  CONSTRAINT uq_asset_network UNIQUE (asset_id)
);

CREATE INDEX idx_asset_network_asset
  ON asset_network_configs(asset_id);

-- =====================================================
-- ASSET RELATION (BOX ↔ CAMERA / TOPOLOGY)
-- =====================================================

CREATE TABLE asset_links (
  id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  parent_asset_id BIGINT NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
  child_asset_id  BIGINT NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
  relation_type   asset_relation_enum NOT NULL DEFAULT 'manage',
  created_at      TIMESTAMPTZ DEFAULT now(),

  CONSTRAINT uq_asset_links UNIQUE (parent_asset_id, child_asset_id),
  CONSTRAINT chk_no_self_link CHECK (parent_asset_id <> child_asset_id)
);

CREATE INDEX idx_asset_links_parent
  ON asset_links(parent_asset_id);

CREATE INDEX idx_asset_links_child
  ON asset_links(child_asset_id);

-- =====================================================
-- WARRANTY CASES
-- =====================================================

CREATE TABLE warranty_cases (
  id                BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  project_id        BIGINT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  asset_id          BIGINT NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
  case_code         VARCHAR(50) UNIQUE,
  issue_title       VARCHAR(150) NOT NULL,
  issue_description TEXT,
  status            warranty_status_enum DEFAULT 'open',
  opened_at         TIMESTAMPTZ DEFAULT now(),
  closed_at         TIMESTAMPTZ,
  created_by        BIGINT REFERENCES users(id),
  created_at        TIMESTAMPTZ DEFAULT now(),
  deleted_at        TIMESTAMPTZ
);

CREATE INDEX idx_warranty_cases_asset
  ON warranty_cases(asset_id);

CREATE INDEX idx_warranty_cases_status
  ON warranty_cases(status);

-- =====================================================
-- WARRANTY LOGS (TIMELINE / PROCESS TRACKING)
-- =====================================================

CREATE TABLE warranty_case_logs (
  id               BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  warranty_case_id BIGINT NOT NULL REFERENCES warranty_cases(id) ON DELETE CASCADE,
  action           VARCHAR(50) NOT NULL, -- open / update / comment / close
  note             TEXT,
  created_by       BIGINT REFERENCES users(id),
  created_at       TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX idx_warranty_logs_case
  ON warranty_case_logs(warranty_case_id);

-- =====================================================
-- AUTO UPDATE updated_at
-- =====================================================

CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = now();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_assets_updated
BEFORE UPDATE ON assets
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_network_updated
BEFORE UPDATE ON asset_network_configs
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();