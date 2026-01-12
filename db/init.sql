CREATE TABLE IF NOT EXISTS ratings_distribution (
  rating INT PRIMARY KEY,
  cnt BIGINT NOT NULL
);

CREATE TABLE IF NOT EXISTS top_movies_avg (
  movie_id INT,
  title TEXT,
  avg_rating DOUBLE PRECISION,
  n_ratings BIGINT,
  updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS top_movies_volume (
  movie_id INT,
  title TEXT,
  n_ratings BIGINT,
  updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS als_rmse (
  run_time TIMESTAMP DEFAULT NOW(),
  rmse DOUBLE PRECISION,
  rank INT,
  reg_param DOUBLE PRECISION,
  max_iter INT
);

CREATE TABLE IF NOT EXISTS recommendations (
  user_id INT,
  movie_id INT,
  title TEXT,
  score DOUBLE PRECISION,
  generated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS user_similarity_edges (
  src INT,
  dst INT,
  similarity DOUBLE PRECISION,
  generated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS user_clusters (
  user_id INT PRIMARY KEY,
  cluster_id BIGINT,
  generated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS streaming_ratings_per_min (
  minute TIMESTAMP,
  cnt BIGINT
);

CREATE TABLE IF NOT EXISTS top_movies_live (
  window_start TIMESTAMP,
  window_end TIMESTAMP,
  movie_id INT,
  title TEXT,
  avg_rating DOUBLE PRECISION,
  n_ratings BIGINT
);
