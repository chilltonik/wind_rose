CREATE TABLE yearly_goals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    record_date DATE NOT NULL,
    year INTEGER NOT NULL,
    month TEXT NOT NULL,
    category TEXT NOT NULL,
    value INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_metrics_date ON yearly_goals(record_date);
CREATE INDEX idx_metrics_category ON yearly_goals(category);