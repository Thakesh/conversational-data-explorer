def build_chart_data(columns: list[str], rows: list, chart_type: str) -> dict | None:
    if not chart_type or not rows or len(columns) < 2:
        return None

    label_idx = 0
    value_idx = len(columns) - 1
    for i in range(len(columns) - 1, -1, -1):
        try:
            float(rows[0][i]) if rows[0][i] is not None else 0
            value_idx = i
            break
        except (ValueError, TypeError):
            continue

    if value_idx == label_idx and len(columns) > 1:
        value_idx = 1

    labels = []
    values = []
    for row in rows[:20]:
        labels.append(str(row[label_idx]) if row[label_idx] is not None else "N/A")
        try:
            values.append(float(row[value_idx]) if row[value_idx] is not None else 0)
        except (ValueError, TypeError):
            values.append(0)

    colors = ["#3B82F6", "#EF4444", "#10B981", "#F59E0B", "#8B5CF6", "#EC4899",
              "#06B6D4", "#84CC16", "#F97316", "#6366F1", "#14B8A6", "#E11D48"]

    return {
        "type": chart_type,
        "labels": labels,
        "datasets": [{"label": columns[value_idx], "data": values, "backgroundColor": colors[:len(labels)]}],
    }
