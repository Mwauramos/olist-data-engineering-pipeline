# Data source and license

This project uses the Olist Brazilian E-Commerce Public Dataset, originally published through Kaggle by Olist. The dataset contains historical marketplace orders from 2016–2018. The [dataset mirror metadata](https://github.com/labzinho/dataset-olist) identifies its license as **CC BY-NC-SA 4.0**. This license is non-commercial and share-alike. The raw CSVs are not committed or redistributed by this repository. Obtain them from the [original Kaggle dataset page](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and follow its current terms and license.

Required files: `olist_customers_dataset.csv`, `olist_geolocation_dataset.csv`, `olist_order_items_dataset.csv`, `olist_order_payments_dataset.csv`, `olist_order_reviews_dataset.csv`, `olist_orders_dataset.csv`, `olist_products_dataset.csv`, `olist_sellers_dataset.csv`, and `product_category_name_translation.csv`.

Ingestion validates headers, calculates SHA-256 checksums, records source row counts, and leaves source files unchanged. Replaying a snapshot is not treated as live transaction capture.

