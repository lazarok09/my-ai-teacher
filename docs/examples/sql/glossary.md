# Glossário SQL por Senioridade (50 Conceitos)

## Iniciante (1–10)

* **1. `SELECT` e `FROM`:** Seleciona colunas específicas de uma tabela sem trazer dados desnecessários.
* **2. `WHERE` e operadores:** Filtra linhas com `=`, `<>`, `AND`, `OR`, `IN`, `BETWEEN` e `LIKE`.
* **3. `ORDER BY`, `LIMIT` e `OFFSET`:** Ordena resultados e restringe quantas linhas são retornadas.
* **4. `DISTINCT`:** Remove linhas duplicadas no conjunto final de resultados.
* **5. `NULL` (`IS NULL`, `COALESCE`):** Trata valores ausentes sem cair na armadilha de usar `= NULL`.
* **6. Tipos de dados básicos:** Escolhe entre `INT`, `NUMERIC`, `TEXT`, `BOOLEAN`, `DATE` e `TIMESTAMP`.
* **7. DML básico (`INSERT`, `UPDATE`, `DELETE`):** Insere, altera e remove registros sempre atentando ao `WHERE`.
* **8. DDL básico (`CREATE`, `ALTER`, `DROP`):** Cria, modifica e exclui tabelas e colunas no banco.
* **9. Agregações (`COUNT`, `SUM`, `AVG`, `MIN`, `MAX`):** Resume múltiplas linhas em métricas únicas.
* **10. `GROUP BY` e `HAVING`:** Agrupa registros por chave e filtra grupos após a agregação.

## Júnior (11–22)

* **11. `INNER JOIN` e `LEFT JOIN`:** Combina tabelas preservando ou filtrando linhas sem correspondência.
* **12. `RIGHT`, `FULL OUTER` e `CROSS JOIN`:** Cobre junções externas completas e produto cartesiano quando preciso.
* **13. `PRIMARY KEY` e `FOREIGN KEY`:** Garante identidade única e integridade referencial entre tabelas.
* **14. Constraints (`NOT NULL`, `UNIQUE`, `CHECK`, `DEFAULT`):** Impõe regras de integridade diretamente no banco.
* **15. `CASE WHEN`:** Aplica lógica condicional dentro de projeções, filtros e agregações.
* **16. `UNION` e `UNION ALL`:** Empilha resultados de queries; `UNION ALL` evita deduplicação custosa.
* **17. Subqueries (`WHERE` e `FROM`):** Aninha consultas para filtros dinâmicos ou tabelas derivadas simples.
* **18. `EXISTS` vs `IN`:** Checa existência parando no 1º match e evita armadilhas de `NULL` no `NOT IN`.
* **19. Normalização (1FN, 2FN, 3FN):** Organiza tabelas para reduzir redundância e anomalias de escrita.
* **20. Ordem lógica de execução:** Entende que `FROM`/`WHERE`/`GROUP BY` rodam antes de `SELECT` e `ORDER BY`.
* **21. Views (`CREATE VIEW`):** Encapsula queries recorrentes como tabelas virtuais para reuso e segurança.
* **22. Transações (`BEGIN`, `COMMIT`, `ROLLBACK`):** Agrupa operações em unidades atômicas de tudo ou nada.

## Pleno / Mid (23–36)

* **23. CTEs (`WITH`):** Quebra queries complexas em blocos nomeados mais legíveis que subqueries aninhadas.
* **24. Window Functions (`ROW_NUMBER`, `RANK`, `DENSE_RANK`):** Ranqueia linhas sem colapsá-las como `GROUP BY`.
* **25. `PARTITION BY` (Window):** Reinicia cálculos analíticos por grupo mantendo todas as linhas visíveis.
* **26. `LAG` e `LEAD`:** Lê linhas anteriores ou seguintes na partição para comparar variações no tempo.
* **27. `UPSERT` (`ON CONFLICT` / `MERGE`):** Insere ou atualiza atomicamente evitando race conditions.
* **28. Agregação condicional (`FILTER (WHERE ...)`):** Calcula várias métricas filtradas em uma só leitura.
* **29. `INTERSECT` e `EXCEPT`:** Compara conjuntos de resultados para achar interseções ou diferenças.
* **30. Índices B-Tree e seletividade:** Acelera buscas e ordenações usando colunas de alta cardinalidade.
* **31. Índices compostos:** Coloca colunas de igualdade antes das de intervalo para aproveitar o índice.
* **32. Queries *SARGable*:** Evita funções em colunas no `WHERE` para não anular o uso de índices.
* **33. `EXPLAIN` e `EXPLAIN ANALYZE`:** Lê planos de execução para achar `Seq Scan`, filtros ruins e custos reais.
* **34. *Keyset pagination* (cursor):** Troca `OFFSET` profundo por filtro na última chave para escalar paginação.
* **35. `WITH RECURSIVE`:** Percorre hierarquias e grafos (árvores, categorias, dependências) em SQL puro.
* **36. JSON/JSONB:** Armazena, consulta e indexa payloads semiestruturados sem quebrar o modelo relacional.

## Sênior (37–46)

* **37. Window Frames (`ROWS`/`RANGE`/`GROUPS`):** Define janelas deslizantes exatas para médias móveis e acumulados.
* **38. `LATERAL` joins (`CROSS`/`OUTER APPLY`):** Subquery correlacionada no `FROM` para top-N por grupo eficiente.
* **39. `GROUPING SETS`, `ROLLUP` e `CUBE`:** Gera subtotais e totais multidimensionais em uma só passagem.
* **40. Materialização de CTE (`MATERIALIZED`):** Controla se o otimizador faz inline ou barreira na execução da CTE.
* **41. Índices avançados (`INCLUDE`, parcial, GIN/GiST/BRIN):** Otimiza *Index Only Scans*, texto, geo e séries temporais.
* **42. Algoritmos de Join (`Nested Loop`, `Hash`, `Merge`):** Diagnostica escolhas do planner por cardinalidade e memória.
* **43. Particionamento físico (*Range*, *List*, *Hash*):** Divide tabelas massivas para *pruning* e `DROP` rápido.
* **44. MVCC, isolamento e anomalias:** Evita *phantom reads* e *write skew* de `READ COMMITTED` a `SERIALIZABLE`.
* **45. Locks e filas (`FOR UPDATE`, `SKIP LOCKED`, `NOWAIT`):** Controla concorrência fina sem travar workers.
* **46. Migrações *zero-downtime* (`CONCURRENTLY`, backfill):** Altera schemas/índices sem travar produção.

## Staff / Especialista (47–50)

* **47. Estatísticas do otimizador e cardinalidade:** Corrige planos ruins com `ANALYZE`, estatísticas estendidas e histogramas.
* **48. Manutenção física (*Vacuum*, *Bloat*, *Fillfactor*, *WAL*):** Controla fragmentação, *write amplification* e *wraparound*.
* **49. Replicação, *Read Replicas* e *Sharding*:** Escala leitura/escrita lidando com *replication lag* e distribuição.
* **50. Arquitetura OLTP vs OLAP e colunar:** Separa cargas transacionais de analíticas via CDC ou engines colunares.
