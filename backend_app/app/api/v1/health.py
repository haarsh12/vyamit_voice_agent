"""Unauthenticated liveness/readiness probes with production monitoring."""

from __future__ import annotations

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse

from app.config.settings import Settings, get_settings
from app.db.session import database_is_ready, get_engine


router = APIRouter(tags=["health"])


@router.get("/health/live")
async def liveness(settings: Settings = Depends(get_settings)) -> dict[str, str]:
    """Report that the API process is alive without revealing any configuration."""

    return {"status": "ok", "service": settings.app_name}


@router.get("/health/ready")
async def readiness(settings: Settings = Depends(get_settings)) -> JSONResponse:
    """Report database reachability; provider secrets are never inspected here."""

    database_ready = await database_is_ready(settings)
    payload: dict[str, object] = {"status": "ok" if database_ready else "degraded", "database": database_ready}
    return JSONResponse(
        content=payload,
        status_code=status.HTTP_200_OK if database_ready else status.HTTP_503_SERVICE_UNAVAILABLE,
    )


@router.get("/health/database")
async def database_health(settings: Settings = Depends(get_settings)) -> JSONResponse:
    """
    Production-grade database health check with connection pool metrics.
    
    Provides insights into:
    - Connection pool utilization
    - Available capacity
    - Potential connection exhaustion
    """

    engine = get_engine()
    
    if engine is None:
        return JSONResponse(
            content={
                "status": "unavailable",
                "message": "Database not configured"
            },
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    
    # Test database connectivity
    is_ready = await database_is_ready(settings)
    
    # Get connection pool statistics
    pool = engine.pool
    pool_size_config = pool.size()
    checked_in = pool.checkedin()
    checked_out = pool.checkedout()
    overflow = pool.overflow()
    max_overflow = pool._max_overflow
    
    # Calculate metrics
    total_capacity = pool_size_config + max_overflow
    connections_in_use = checked_out
    connections_available = checked_in
    overflow_in_use = overflow
    utilization_percent = round((connections_in_use / total_capacity) * 100, 2) if total_capacity > 0 else 0
    
    # Determine health status
    health_status = "healthy"
    warnings = []
    
    if not is_ready:
        health_status = "unavailable"
        warnings.append("Cannot connect to database")
    elif utilization_percent > 90:
        health_status = "critical"
        warnings.append(f"Pool utilization critical: {utilization_percent}%")
    elif utilization_percent > 75:
        health_status = "warning"
        warnings.append(f"Pool utilization high: {utilization_percent}%")
    
    if overflow > 0:
        warnings.append(f"Using overflow connections: {overflow}/{max_overflow}")
    
    payload = {
        "status": health_status,
        "connected": is_ready,
        "pool": {
            "size": pool_size_config,
            "checked_in": checked_in,
            "checked_out": checked_out,
            "overflow": overflow,
            "max_overflow": max_overflow,
            "total_capacity": total_capacity,
            "utilization_percent": utilization_percent,
        },
        "metrics": {
            "connections_in_use": connections_in_use,
            "connections_available": connections_available,
            "overflow_in_use": overflow_in_use,
        },
        "warnings": warnings if warnings else None,
        "recommendations": _get_recommendations(utilization_percent, overflow, max_overflow),
    }
    
    return JSONResponse(
        content=payload,
        status_code=status.HTTP_200_OK if health_status in ["healthy", "warning"] else status.HTTP_503_SERVICE_UNAVAILABLE,
    )


def _get_recommendations(utilization: float, overflow: int, max_overflow: int) -> list[str] | None:
    """Generate actionable recommendations based on pool metrics."""
    
    recommendations = []
    
    if utilization > 90:
        recommendations.append("URGENT: Increase pool_size or max_overflow in session.py")
        recommendations.append("Consider scaling horizontally (more backend instances)")
        recommendations.append("Review slow queries that hold connections")
    elif utilization > 75:
        recommendations.append("Monitor pool usage closely")
        recommendations.append("Consider increasing pool capacity during traffic spikes")
    
    if overflow > 0:
        recommendations.append("Overflow connections in use - traffic spike detected")
        if overflow >= max_overflow:
            recommendations.append("CRITICAL: Max overflow reached - new requests will fail")
    
    return recommendations if recommendations else None
