import csv
from pathlib import Path

import pytest

from olist_pipeline.ingest import TABLES, ingest, inspect_csv, selected_table_names


def test_manifest_covers_nine_expected_source_files():
    assert len(TABLES) == 9
    assert {details[0] for details in TABLES.values()} == {
        "olist_customers_dataset.csv", "olist_geolocation_dataset.csv",
        "olist_order_items_dataset.csv", "olist_order_payments_dataset.csv",
        "olist_order_reviews_dataset.csv", "olist_orders_dataset.csv",
        "olist_products_dataset.csv", "olist_sellers_dataset.csv",
        "product_category_name_translation.csv",
    }


def test_inspect_csv_counts_records_and_hashes_file(tmp_path: Path):
    source = tmp_path / "mini.csv"
    source.write_text('id,comment\n1,"text, with comma"\n2,"line one\nline two"\n', encoding="utf-8")
    rows, checksum = inspect_csv(source, ("id", "comment"))
    assert rows == 2
    assert len(checksum) == 64


def test_inspect_csv_ignores_blank_records_but_preserves_multiline_values(tmp_path: Path):
    source = tmp_path / "blank-records.csv"
    source.write_text('id,comment\n1,"text\n\ncontinued"\n\n2,ok\n', encoding="utf-8")
    rows, _ = inspect_csv(source, ("id", "comment"))
    assert rows == 2


def test_inspect_csv_rejects_changed_header(tmp_path: Path):
    source = tmp_path / "changed.csv"
    source.write_text("unexpected,value\n1,2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Unexpected header"):
        inspect_csv(source, ("id", "value"))


def test_raw_primary_key_definition_covers_duplicate_prone_facts():
    assert TABLES["order_items"][2] == ("order_id", "order_item_id")
    assert TABLES["order_payments"][2] == ("order_id", "payment_sequential")
    assert TABLES["order_reviews"][2] == ("review_id", "order_id")

def test_repeated_table_selection_is_idempotent():
    assert selected_table_names(["orders", "orders", "customers"]) == ["orders", "customers"]


def test_unknown_table_selection_fails_before_database_connection():
    with pytest.raises(ValueError, match="Unknown raw tables"):
        selected_table_names(["unknown"])


def test_incremental_load_requires_explicit_keyed_tables_before_connecting():
    with pytest.raises(ValueError, match="requires explicit --table"):
        ingest(Path("missing"), mode="incremental")
    with pytest.raises(ValueError, match="without a stable key"):
        ingest(Path("missing"), selected=["geolocation"], mode="incremental")
