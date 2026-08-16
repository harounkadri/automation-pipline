
-- PostgreSQL Star Schema with Partitioning
CREATE TABLE dim_date (...);
CREATE TABLE dim_product (...);
CREATE TABLE dim_customer (...);
CREATE TABLE dim_wilaya (...);
CREATE TABLE dim_status (...);
CREATE TABLE dim_payment (...);
CREATE TABLE sales_facts (...) PARTITION BY RANGE (date_id);
-- Add monthly partitions as needed.
