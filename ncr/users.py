from ncr.exceptions import ActorError

def require_user(cursor, user_id, role=None):
    if not isinstance(user_id, str) or not user_id.strip():
        raise ActorError("Provide a valid actor ID.", "ACTOR_REQUIRED")

    # Use the stored ID for audit entries even if the client used different casing.
    cursor.execute("SELECT user_id, `role` FROM users WHERE user_id = %s AND is_active = TRUE",
                   (user_id.strip(),))
    user = cursor.fetchone()
    if user is None:
        raise ActorError("Unknown or inactive user.", "INACTIVE_OR_UNKNOWN_USER")
    if role and user["role"] != role:
        raise ActorError(f"This action requires the {role} role.")
    return user["user_id"]