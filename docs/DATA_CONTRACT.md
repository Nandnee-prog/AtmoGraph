# AtmoGraph Unified Multi-Dataset Data Contract

## 1. Purpose

AtmoGraph uses three datasets:
- Sectivia: Real-company supply-chain relationships.
- AnonNet: An anonymised network for scalability testing.
- Synthetic: Infrastructure dependencies and disruption simulation.

All datasets should follow a common graph representation to support consistent processing and integration.

## 2. Common Node Structure

| Field | Description |
|---|---|
| node_id | Unique internal identifier |
| node_type | Entity category |
| dataset_source | SECTIVIA, ANONNET or SYNTHETIC |
| source_id | Original identifier from source dataset |
| attributes | Additional entity properties |

Node identifiers must be collision-safe across datasets. Original source identifiers should be preserved for traceability.

## 3. Common Edge Structure

| Field | Description |
|---|---|
| edge_id | Optional unique relationship identifier |
| source | Starting node identifier |
| target | Destination node identifier |
| relationship_type | Semantic relationship category |
| dataset_source | Originating dataset |
| source_id | Original relationship identifier, when available |
| attributes | Additional relationship properties |

Relationship type and transportation route must remain separate concepts. For example, SUPPLIES_TO describes a business relationship, while sea, air and road describe transportation modes.

## 4. Dataset-Specific Attributes

The common structure should support different properties without forcing identical attributes across datasets.

- Sectivia: Company and supplier information.
- AnonNet: Anonymised identifiers and network properties.
- Synthetic: Risk scores, lead times and capacities.

Additional attributes should be retained wherever supported by the source dataset.

## 5. Compatibility With Existing AtmoGraph Pipeline

The existing project uses:

- node_id and node_type for node identification.
- data_source for dataset provenance.
- source and target for graph relationships.
- route_type for transportation information.
- column_map.yaml for external column mapping.
- schema.yaml for data validation and cleaning.

The proposed dataset_source can initially be mapped to the existing data_source field.

The relationship_type field requires a separate integration decision because the existing Neo4j ingestion implementation uses SHIPS_TO relationships.

Existing fields and API expectations must not be changed without checking downstream dependencies.

## 6. Integration Requirements

1. Preserve original source identifiers.
2. Prevent node ID collisions across datasets.
3. Validate source and target references.
4. Retain dataset provenance after cleaning.
5. Support dataset-specific attributes.
6. Document external column mappings.
7. Verify Neo4j and GNN compatibility before schema changes.

## 7. Pending Decisions

- Actual source column names and sample records.
- Final node_type categories.
- Relationship-type vocabulary.
- Global node and edge ID generation strategy.
- Duplicate entity handling across datasets.
- Dataset-specific attribute mapping into Neo4j.

## 8. Current Status

This document defines the proposed common data contract.

It does not claim that Sectivia or AnonNet has been integrated or validated.

The existing Synthetic pipeline remains unchanged. Schema and ingestion modifications should follow after team approval and review of representative datasets.
