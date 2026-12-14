CREATE DATABASE ncr_db;
use ncr_db;

create table ncr (
    ncr_id char(36) primary key,
    source enum('incoming','in_process','final','customer','audit') not null,
    item_id varchar(50) not null,
    lot_id char(36) null,
    serial_no varchar(50) null,
    quantity decimal(12,3) not null,
    severity enum('minor','major','critical') not null,
    description text not null,
    status enum('open','contained','investigating','capa_open','verifying','closed')
    default 'open',

    repeat_flag boolean default false,
    detected_at datetime default current_timestamp,
    detected_by varchar(50) not null,
    closing_note text null
);


create table containment (
    containment_id int auto_increment primary key,
    ncr_id char(36) not null,
    action text not null,
    owner varchar(50) not null,
    done_at datetime null,
    lot_hold boolean default false,

    foreign key (ncr_id) references ncr(ncr_id)
);


create table rca (
    ncr_id char(36) primary key,
    method enum('5why','fishbone') not null,
    problem_statement text not null,
    cause_chain json not null,
    root_cause_category enum('man','machine','material','method','measurement','environment') not null,
    approved_by varchar(50) null,
    approved_at datetime null,

    foreign key (ncr_id) references ncr(ncr_id)
);


create table capa (
    capa_id char(36) primary key,
    ncr_id char(36) not null,
    type enum('corrective','preventive') not null,
    action text not null,
    owner varchar(50) not null,
    due_date date not null,
    status enum('open','in_progress','implemented','verified','closed') default 'open',
    implemented_at datetime null,
    effectiveness_result enum('effective','not_effective') null,
    evidence_ref varchar(200) null,

    foreign key (ncr_id) references ncr(ncr_id)
);

create table transition_log (
    id bigint auto_increment primary key,
    entity enum('ncr','capa') not null,
    entity_id char(36) not null,
    from_status varchar(20) null,
    to_status varchar(20) not null,
    actor varchar(50) not null,
    at datetime default current_timestamp
);
