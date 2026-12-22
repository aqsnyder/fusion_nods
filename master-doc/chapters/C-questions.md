+++
title = "Open questions"
lead = "Each one names what answers it. Answered ones are crossed out and stay in the list."
reads = []
+++
{% for part in ["Waiting on a vendor", "To settle from datasheets before a schematic", "To settle on the bench (stage 1)", "Mechanical and optical"] %}
### {{ part }}

{{ page_table("docs/open-questions.md", part, cls="tight", anchor=0) }}

{% endfor %}
