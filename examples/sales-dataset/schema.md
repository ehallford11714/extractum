# Column dictionary

## orders

| column | meaning |
| --- | --- |
| `order_id` | shipment identifier |
| `sku` | stock keeping unit |
| `qty` | units in the carton |
| `region` | west / east / south / north |
| `shipped_at` | calendar day the carton left |
| `status` | shipped, held, or returned |

## returns

| column | meaning |
| --- | --- |
| `return_id` | return ticket |
| `order_id` | originating shipment |
| `reason` | damaged_carton or wrong_sku |
