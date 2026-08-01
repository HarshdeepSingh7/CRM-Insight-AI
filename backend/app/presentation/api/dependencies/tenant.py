from fastapi import Header, HTTPException, status


def get_tenant_id(
    x_tenant_id: int = Header(..., description="Active logical tenant isolation ID.")
) -> int:
    """Dependency extracting the X-Tenant-ID parameter from HTTP headers."""
    if x_tenant_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid tenant identifier boundary."
        )
    return x_tenant_id
