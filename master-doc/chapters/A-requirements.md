+++
title = "Requirements"
lead = "Numbered, so that boards, code and tests can point to them. Must, Should and Could say how much it matters. P marks what the bench prototype has to meet as well. Numbers in italics are estimates."
reads = []
+++
{% for part in ["System", "Latency", "Thermal channel", "Low-light channel", "Display and eyepiece", "Registration", "Power", "Mechanical", "Toughness", "Aiming", "Compliance"] %}
### {{ part }}

{{ page_table("docs/requirements.md", part, cls="tight", anchor=0) }}

{% endfor %}
