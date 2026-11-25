DIMENSOES = {
    "product": (
        """
        SELECT
            produto.ProductID AS product_id,
            produto.Name AS product_name,
            produto.ProductNumber AS product_number,
            subcategoria.Name AS subcategory,
            categoria.Name AS category,
            produto.StandardCost AS standard_cost,
            produto.ListPrice AS list_price,
            (
                SELECT MAX(valor_modificacao)
                FROM (
                    VALUES
                        (produto.ModifiedDate),
                        (COALESCE(subcategoria.ModifiedDate, CONVERT(datetime, '19000101'))),
                        (COALESCE(categoria.ModifiedDate, CONVERT(datetime, '19000101')))
                ) AS modificacoes(valor_modificacao)
            ) AS modified_at
        FROM Production.Product AS produto
        LEFT JOIN Production.ProductSubcategory AS subcategoria
            ON produto.ProductSubcategoryID = subcategoria.ProductSubcategoryID
        LEFT JOIN Production.ProductCategory AS categoria
            ON subcategoria.ProductCategoryID = categoria.ProductCategoryID
        """,
        [
            "product_id",
            "product_name",
            "product_number",
            "subcategory",
            "category",
            "standard_cost",
            "list_price",
            "modified_at",
        ],
        "product_id",
    ),
    "customer": (
        """
        SELECT
            cliente.CustomerID AS customer_id,
            COALESCE(
                NULLIF(
                    LTRIM(RTRIM(CONCAT(pessoa.FirstName, ' ', pessoa.LastName))),
                    ''
                ),
                cliente.AccountNumber
            ) AS customer_name,
            cliente.AccountNumber AS account_number,
            (
                SELECT MAX(valor_modificacao)
                FROM (
                    VALUES
                        (cliente.ModifiedDate),
                        (COALESCE(pessoa.ModifiedDate, CONVERT(datetime, '19000101')))
                ) AS modificacoes(valor_modificacao)
            ) AS modified_at
        FROM Sales.Customer AS cliente
        LEFT JOIN Person.Person AS pessoa
            ON cliente.PersonID = pessoa.BusinessEntityID
        """,
        [
            "customer_id",
            "customer_name",
            "account_number",
            "modified_at",
        ],
        "customer_id",
    ),
    "territory": (
        """
        SELECT
            TerritoryID AS territory_id,
            Name AS territory_name,
            CountryRegionCode AS country_region_code,
            [Group] AS territory_group,
            ModifiedDate AS modified_at
        FROM Sales.SalesTerritory
        """,
        [
            "territory_id",
            "territory_name",
            "country_region_code",
            "territory_group",
            "modified_at",
        ],
        "territory_id",
    ),
    "salesperson": (
        """
        SELECT
            vendedor.BusinessEntityID AS salesperson_id,
            COALESCE(
                NULLIF(
                    LTRIM(RTRIM(CONCAT(pessoa.FirstName, ' ', pessoa.LastName))),
                    ''
                ),
                'Vendedor ' + CAST(vendedor.BusinessEntityID AS varchar(20))
            ) AS salesperson_name,
            (
                SELECT MAX(valor_modificacao)
                FROM (
                    VALUES
                        (vendedor.ModifiedDate),
                        (COALESCE(pessoa.ModifiedDate, CONVERT(datetime, '19000101')))
                ) AS modificacoes(valor_modificacao)
            ) AS modified_at
        FROM Sales.SalesPerson AS vendedor
        LEFT JOIN Person.Person AS pessoa
            ON vendedor.BusinessEntityID = pessoa.BusinessEntityID
        """,
        [
            "salesperson_id",
            "salesperson_name",
            "modified_at",
        ],
        "salesperson_id",
    ),
}

CONSULTA_VENDAS = """
SELECT
    pedido.SalesOrderID AS sales_order_id,
    detalhe.SalesOrderDetailID AS sales_order_detail_id,
    CAST(pedido.OrderDate AS date) AS order_date,
    detalhe.ProductID AS product_id,
    COALESCE(pedido.CustomerID, -1) AS customer_id,
    COALESCE(pedido.TerritoryID, -1) AS territory_id,
    COALESCE(pedido.SalesPersonID, -1) AS salesperson_id,
    detalhe.OrderQty AS order_qty,
    detalhe.UnitPrice AS unit_price,
    detalhe.UnitPriceDiscount AS unit_price_discount,
    CAST(detalhe.OrderQty * detalhe.UnitPrice AS decimal(19,4)) AS gross_amount,
    CAST(
        detalhe.OrderQty * detalhe.UnitPrice - detalhe.LineTotal
        AS decimal(19,4)
    ) AS discount_amount,
    detalhe.LineTotal AS net_amount,
    CAST(
        detalhe.OrderQty * produto.StandardCost
        AS decimal(19,4)
    ) AS estimated_cost,
    CASE
        WHEN pedido.ShipDate IS NULL THEN NULL
        ELSE DATEDIFF(day, pedido.OrderDate, pedido.ShipDate)
    END AS shipping_days,
    (
        SELECT MAX(valor_modificacao)
        FROM (
            VALUES
                (pedido.ModifiedDate),
                (detalhe.ModifiedDate),
                (produto.ModifiedDate)
        ) AS modificacoes(valor_modificacao)
    ) AS modified_at
FROM Sales.SalesOrderHeader AS pedido
INNER JOIN Sales.SalesOrderDetail AS detalhe
    ON pedido.SalesOrderID = detalhe.SalesOrderID
INNER JOIN Production.Product AS produto
    ON detalhe.ProductID = produto.ProductID
"""

COLUNAS_VENDAS = [
    "sales_order_id",
    "sales_order_detail_id",
    "order_date",
    "product_id",
    "customer_id",
    "territory_id",
    "salesperson_id",
    "order_qty",
    "unit_price",
    "unit_price_discount",
    "gross_amount",
    "discount_amount",
    "net_amount",
    "estimated_cost",
    "shipping_days",
    "source_modified_at",
]
