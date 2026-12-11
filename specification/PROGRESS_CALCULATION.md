# Progress calculation — normative

# 15. PROGRESS CALCULATION

Progress must be calculated from execution states.

Define:

- T = total number of checklist items.
- C = number of Completed items.
- N = number of Not Applicable items.
- P = number of Pending items.
- A = number of applicable items.

Required relationships:

```text
T = C + N + P
A = T - N
```

When A is greater than zero:

```text
Progress = C / A × 100
```

When A is zero:

```text
Progress = undefined
```

Display undefined progress as N/A or an em dash.

Do not display 100% when all items are Not Applicable.

## 15.1 Display rounding

- Calculate progress using the exact item counts.
- Round displayed percentages to the nearest whole number, with half values rounded upward.
- If Pending items remain, cap the displayed integer percentage at 99%.
- Display 100% only when every applicable item is Completed and at least one applicable item exists.
- Progress bars may use the unrounded numerical proportion.

Example:

```text
Total: 10
Completed: 6
Not Applicable: 2
Pending: 2

Applicable: 8
Progress: 75%
```

## 15.2 Section progress

Apply the same calculation independently to each section.

Empty sections have undefined progress.

## 15.3 Overall application progress

Calculate overall progress from aggregate applicable item counts across active Runs.

Do not calculate the arithmetic average of individual checklist percentages.

Templates must not contribute to overall execution progress.

## 15.4 Derived data

Do not store the following fields in UCF:

- progress
- percentage
- totalItems
- completedItems
- pendingItems
- sectionProgress
- overallProgress

These values must always be calculated dynamically.

Completion percentage must not be presented as a guarantee of regulatory compliance, safety or inspection success.

---


The reference API exposes exact counts and a rational fraction (or None), plus
display_percent (integer or None). calculate(document) covers all items;
calculate(document, None) selects unsectioned items; a section ID selects that
section, including empty sections. aggregate(documents) excludes Templates.
Callers supply active Runs; UCF stores no active/inactive flag.
