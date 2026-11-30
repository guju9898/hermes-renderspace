"""Tool schemas for the Renderspace plugin — what the LLM sees."""

CREATE_RENDER = {
    "name": "renderspace_create_render",
    "description": (
        "Create a photorealistic design concept render from a photo of a real "
        "job site using the Renderspace API. Use when the user wants to "
        "visualise a finished landscape, exterior, or interior project from a "
        "photo of the actual site — e.g. showing a client a pool, backyard, "
        "patio, remodel, or room design before quoting or building. The call "
        "is synchronous and returns the completed render, including its "
        "image_url. Each successful render charges 2 credits to the user's "
        "Renderspace account. Renders are concept visualisations for sales "
        "and design conversations — never construction documents or permit "
        "plans."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "space_type": {
                "type": "string",
                "enum": ["landscape", "exterior", "interior"],
                "description": "The kind of space in the source photo.",
            },
            "image_url": {
                "type": "string",
                "description": "Publicly reachable URL of the job-site photo to render from.",
            },
            "instruction": {
                "type": "string",
                "description": (
                    "Optional natural-language design brief, e.g. 'Modern "
                    "backyard with a linear pool, warm evening lighting, and "
                    "tropical planting.'"
                ),
            },
            "options": {
                "type": "object",
                "description": "Optional structured design options object, passed through to the API.",
            },
            "prompt": {
                "type": "string",
                "description": "Optional full prompt override.",
            },
            "realism": {
                "type": "number",
                "minimum": 0,
                "maximum": 100,
                "description": "Optional realism level, 0-100.",
            },
            "idempotency_key": {
                "type": "string",
                "description": (
                    "Optional idempotency key; reusing a key returns the "
                    "prior render instead of charging again."
                ),
            },
        },
        "required": ["space_type", "image_url"],
    },
}

GET_RENDER = {
    "name": "renderspace_get_render",
    "description": (
        "Fetch one Renderspace render by its ID (UUID). Returns its status "
        "(queued, running, completed, or failed), the result image_url when "
        "completed, and the credits charged."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "id": {
                "type": "string",
                "description": "The render ID (UUID) returned by renderspace_create_render.",
            },
        },
        "required": ["id"],
    },
}

LIST_RENDERS = {
    "name": "renderspace_list_renders",
    "description": (
        "List the user's recent Renderspace renders, most recent first. "
        "Use to check what renders already exist before creating a new one."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "limit": {
                "type": "integer",
                "minimum": 1,
                "maximum": 100,
                "default": 20,
                "description": "How many renders to return (1-100, default 20).",
            },
        },
        "required": [],
    },
}

GET_CREDITS = {
    "name": "renderspace_get_credits",
    "description": (
        "Check the Renderspace plan and credit balance for the user's API "
        "key (plan_id, credits_remaining, monthly_limit, period_start, "
        "near_limit). Does not consume credits. Call before a batch of "
        "renders to confirm enough credits remain — each successful render "
        "costs 2 credits."
    ),
    "parameters": {
        "type": "object",
        "properties": {},
        "required": [],
    },
}
