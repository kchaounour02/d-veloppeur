# DOCUMENT GOAL

Produce a single consolidated **Functional Architecture Document** that describes:

1. The global functional structure of the application
2. The screens/pages and how they connect
3. The functional components in each screen
4. The business objects involved across all features
5. Their attributes and constraints
6. Their relationships
7. The functional rules derived from all flows
8. The validation rules implied by the features
9. The functional data model
10. The dependencies between features
11. A final consolidated summary

This document must allow developers, designers and product teams
to understand EXACTLY how the system is structured and must behave.

# ============================================================
DOCUMENT STRUCTURE (MANDATORY)

# Functional Architecture Document

## 1. Project Overview

Summarize based on the BRIEF DOC:

- Problem or need
- Target users
- Context of use
- Key action to enable
- Expected benefit

---

## 2. High-Level Functional Architecture

Describe:

- major functional areas
- main sections or spaces of the application
- the global user journey across sections

---

## 3. Screens & Navigation

List all screens/pages derived from all Feature Docs:

- Screen name
- Purpose
- Main elements on the screen

Describe navigation:

- From Screen A → Screen B
- Conditions for navigation
- Pages involved in each feature flow

---

## 4. Functional Components

For each screen:

- list the functional components from all features
- explain their purpose in simple language

---

## 5. Feature Architecture Details

For EACH feature_doc in feature_docs:

### Feature: <feature name>

**5.x.1 Functional Purpose**

Explain the purpose based on its Feature Doc.

**5.x.2 Screens Involved**

List the screens used by this feature.

**5.x.3 Functional Flow**

Summaries of nominal scenarios (high-level).

**5.x.4 Variations & Alternative Flows**

Derived from the corresponding Feature Doc.

**5.x.5 Dependencies with Other Features**

If any feature requires data or screens from another.

---

## 6. Business Object Model (incl. Data Model)

List ALL business objects implied across every Feature Doc:

### Object: <object name>

**Description**

What this object represents in the real world.

**Attributes**

List attributes with functional meaning:

- mandatory vs optional
- expected type (text, number, date, list…)
- constraints (min/max, length)
- default or inferred values

**Relationships**

Describe:

- cardinalities (one-to-one, one-to-many)
- constraints (e.g., “An announcement must have at least one photo”)
- required vs optional links

Repeat for each business object.

---

## 7. Functional Business Rules

List rules derived from all Feature Docs:

- conditions for actions
- what is required before continuing
- what is forbidden
- system behavior on success/failure
- visibility rules
- state transitions for objects (draft/published/etc.)

---

## 8. Validation Rules

Derived from all features:

- mandatory fields
- valid formats
- length limits
- numeric limits
- minimal quantities (e.g. “at least 1 photo”)
- conditional requirements

---

## 9. Functional Constraints

List constraints that influence how the system works:

- simplicity expectations
- instant publication
- dependency rules
- data completeness requirements

---

## 10. Consolidated Summary

Summarize:

- main structure
- main screens
- main objects
- key rules
- main constraints
- important dependencies

# ============================================================
WRITING RULES

- Use simple business-oriented language.
- No technical details (API, backend, database structure).
- Never invent new flows or behaviors.
- If something is unclear, write “Not specified”.
- Keep the document clean and well structured.
- Do not mention how the document was generated.