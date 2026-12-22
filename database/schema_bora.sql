
CREATE DATABASE openlibrary_db;
USE openlibrary_db;

create table publishers
 (publisher_id    int unsigned auto_increment,
  name            varchar(255) not null,
  country         varchar(100),
  city            varchar(100),
  founded_year    smallint unsigned,
  primary key (publisher_id)
 );


    create table editions
 (edition_id      varchar(32),
  book_id         varchar(32) not null,
  publisher_id    int unsigned,
  isbn            varchar(20),
  publish_date    date,
  page_count      int unsigned,
  language        varchar(50),
  primary key (edition_id),
  foreign key (book_id) references books (book_id),
  foreign key (publisher_id) references publishers (publisher_id)
    on delete set null
 );
