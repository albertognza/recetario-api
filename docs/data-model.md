# Data model

```mermaid
erDiagram
    ingredients ||--o{ ingredient_prices : has
    recipes ||--o{ recipe_items : contains
    ingredients |o--o{ recipe_items : "used in"
    recipes |o--o{ recipe_items : "used as subrecipe"

    ingredients {
        int id PK
        string name
    }
    ingredient_prices {
        int id PK
        int ingredient_id FK
        decimal price
        decimal package_qty
        string unit
        date price_date
    }
    recipes{
      int id PK
      string name
      string unit
      decimal quantity
      int portions
    }
    recipe_items{
      int id PK
      int recipe_id FK
      decimal quantity
      int ingredient_id FK
      int subrecipe_id FK
      string unit
    }
```

## Decisions

1. Prices have a date because they change over time, and we need to know which one is the latest
2. Each recipe item has an ingredient or a subrecipe, never both, because each item has only one quantity and one unit.
3. The cost is not stored because it is calculated from the ingredients prices.If a price changes, a stored cost would be out of date.