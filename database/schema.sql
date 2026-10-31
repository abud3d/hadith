-- Hadith Encyclopedia: bibliographic catalog schema
-- PostgreSQL 14+ compatible. Metadata only; no hadith texts.
BEGIN;
CREATE TABLE authors (author_id TEXT PRIMARY KEY, name_ar TEXT NOT NULL, name_en TEXT, birth_year_hijri TEXT, death_year_hijri TEXT, biography TEXT, verification_status TEXT NOT NULL DEFAULT 'needs_review' CHECK (verification_status IN ('candidate','needs_review','verified')), created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW());
CREATE TABLE author_aliases (alias_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, author_id TEXT NOT NULL REFERENCES authors(author_id) ON DELETE CASCADE, alias TEXT NOT NULL, UNIQUE(author_id, alias));
CREATE TABLE book_categories (category_id TEXT PRIMARY KEY, name_ar TEXT NOT NULL, description_ar TEXT, parent_category_id TEXT REFERENCES book_categories(category_id), display_order INTEGER NOT NULL DEFAULT 0);
CREATE TABLE books (book_id TEXT PRIMARY KEY, title_ar TEXT NOT NULL, title_en TEXT, author_id TEXT NOT NULL REFERENCES authors(author_id), description_ar TEXT, bibliographic_status TEXT NOT NULL DEFAULT 'candidate' CHECK (bibliographic_status IN ('candidate','needs_review','verified')), created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW());
CREATE TABLE book_aliases (alias_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, book_id TEXT NOT NULL REFERENCES books(book_id) ON DELETE CASCADE, alternate_title TEXT NOT NULL, UNIQUE(book_id, alternate_title));
CREATE TABLE book_category_map (book_id TEXT NOT NULL REFERENCES books(book_id) ON DELETE CASCADE, category_id TEXT NOT NULL REFERENCES book_categories(category_id), is_primary BOOLEAN NOT NULL DEFAULT FALSE, PRIMARY KEY (book_id, category_id));
CREATE UNIQUE INDEX one_primary_category_per_book ON book_category_map(book_id) WHERE is_primary = TRUE;
CREATE TABLE publishers (publisher_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, name TEXT NOT NULL, location TEXT, website_url TEXT);
CREATE TABLE editors (editor_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE editions (edition_id TEXT PRIMARY KEY, book_id TEXT NOT NULL REFERENCES books(book_id), publisher_id BIGINT REFERENCES publishers(publisher_id), editor_id BIGINT REFERENCES editors(editor_id), edition_label TEXT, publication_year TEXT, volume_count INTEGER CHECK (volume_count IS NULL OR volume_count > 0), isbn TEXT, bibliographic_source_url TEXT, verification_status TEXT NOT NULL DEFAULT 'needs_review' CHECK (verification_status IN ('candidate','needs_review','verified')), rights_status TEXT NOT NULL DEFAULT 'not_verified' CHECK (rights_status IN ('not_applicable_metadata_only','not_verified','permission_requested','permitted','restricted','denied')), notes TEXT);
CREATE TABLE bibliographic_sources (source_id TEXT PRIMARY KEY, source_name TEXT NOT NULL, source_url TEXT NOT NULL, source_type TEXT NOT NULL, accessed_at TIMESTAMPTZ, notes TEXT);
CREATE TABLE book_verifications (verification_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, book_id TEXT NOT NULL REFERENCES books(book_id) ON DELETE CASCADE, source_id TEXT NOT NULL REFERENCES bibliographic_sources(source_id), verified_field TEXT NOT NULL, evidence_note TEXT, reviewed_at TIMESTAMPTZ, reviewer TEXT);
CREATE INDEX books_author_idx ON books(author_id);
CREATE INDEX book_category_category_idx ON book_category_map(category_id);
CREATE INDEX editions_book_idx ON editions(book_id);
COMMIT;
