-- REVIEW ONLY. Do not run automatically. MySQL 8 / cloudready_ops.
CREATE TABLE IF NOT EXISTS SimulationRuns (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    simulation_type ENUM('brute_force','unauthorized_access','file_integrity') NOT NULL,
    status ENUM('PENDING','RUNNING','COMPLETED','WAITING_FOR_WAZUH','DETECTED','FAILED') NOT NULL DEFAULT 'PENDING',
    started_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    completed_at TIMESTAMP(6) NULL,
    PRIMARY KEY (id),
    INDEX idx_simulation_runs_started (started_at),
    INDEX idx_simulation_runs_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS SecurityEvents (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    simulation_id BIGINT UNSIGNED NOT NULL,
    event_type ENUM('BRUTE_FORCE','UNAUTHORIZED_ACCESS','FILE_INTEGRITY') NOT NULL,
    severity ENUM('LOW','MEDIUM','HIGH','CRITICAL') NOT NULL,
    message VARCHAR(1024) NOT NULL,
    created_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id),
    CONSTRAINT fk_security_events_simulation FOREIGN KEY (simulation_id)
        REFERENCES SimulationRuns(id) ON UPDATE RESTRICT ON DELETE RESTRICT,
    INDEX idx_security_events_created (created_at),
    INDEX idx_security_events_type_severity (event_type, severity),
    INDEX idx_security_events_simulation (simulation_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

