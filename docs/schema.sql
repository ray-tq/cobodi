PRAGMA foreign_keys=ON;
CREATE TABLE users(id TEXT PRIMARY KEY NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE athlete_profiles(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE athlete_goals(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE lifestyle_constraints(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE health_profiles(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE data_providers(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE sync_jobs(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE raw_provider_data(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE activities(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE activity_laps(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE activity_metrics(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE fitness_snapshots(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE recovery_snapshots(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE training_plans(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE training_plan_versions(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE training_phases(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE scheduled_workouts(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE workout_executions(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE workout_feedback(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE readiness_assessments(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE limiting_factors(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE research_sources(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE research_reviews(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE coaching_methodologies(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE interventions(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE intervention_versions(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE coaching_recommendations(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE intervention_outcomes(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE coaching_decisions(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE meal_logs(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE food_items(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE nutrition_estimates(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE body_measurements(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE pain_logs(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE races(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE race_strategies(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE weekly_reports(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE TABLE audit_logs(
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 id TEXT NOT NULL, observed_at TEXT NOT NULL, available_at TEXT NOT NULL,
 provenance TEXT NOT NULL, version TEXT NOT NULL,
 payload TEXT NOT NULL CHECK(json_valid(payload)),
 PRIMARY KEY(user_id,id));
CREATE UNIQUE INDEX activity_source ON activities(user_id,provenance);