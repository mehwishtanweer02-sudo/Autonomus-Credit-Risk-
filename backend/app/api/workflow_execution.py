import logging
from fastapi.responses import StreamingResponse
from fastapi import APIRouter, HTTPException
from app.graph.workflow import build_graph
import json
import asyncio

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/underwriting",
    tags=["Underwriting"]
)

graph = build_graph()


@router.post("/{application_id}/analyze")
async def analyze_application(application_id: str):

    initial_state = {
        "application_id": application_id,
        "workflow_status": "STARTED",
        "completed_agents": ["START"],
        "warnings": [],
        "errors": []
    }

    try:
        logger.info(
            "Starting underwriting workflow: %s",
            application_id
        )

        result = None

        for state in graph.stream(
            initial_state,
            stream_mode="values"
        ):
            result = state

            # logger.info(
            #     "Graph state update: %s",
            #     state
            # )
            logger.info("Agent executed: %s",state.get("completed_agents")[-1])

        logger.info(
            "Workflow completed: %s",
            application_id
        )

        return {
            "application_id": application_id,
            "status": result.get("workflow_status"),
            "recommendation": result.get("recommendation"),
            "risk": {
                "score": result.get("risk_score"),
                "level": result.get("risk_level")
            },
            "report": result.get("final_report")
        }

    except Exception:
        logger.exception(
            "Workflow failed for application %s",
            application_id
        )

        raise HTTPException(
            status_code=500,
            detail="Underwriting workflow execution failed"
        )






@router.post("/{application_id}/analyze/stream")
async def analyze_application_stream(application_id: str):

    initial_state = {
        "application_id": application_id,
        "workflow_status": "STARTED",
        "completed_agents": ["START"],
        "warnings": [],
        "errors": [],
    }

    async def event_generator():

        yield (
            "event: workflow_started\n"
            f"data: {json.dumps({
                'application_id': application_id,
                'status': 'STARTED'
            })}\n\n"
        )

        try:

            iterator = graph.stream(
                initial_state,
                stream_mode=["updates", "custom"],
            )

            while True:

                try:
                    chunk = await asyncio.to_thread(
                        next,
                        iterator,
                        None,
                    )

                except Exception as exc:

                    logger.exception(
                        "Graph execution failed"
                    )

                    yield (
                        "event: workflow_error\n"
                        f"data: {json.dumps({
                            'message': str(exc)
                        })}\n\n"
                    )

                    return

                if chunk is None:
                    break

                # ----------------------------------------
                # Multiple stream modes
                # ----------------------------------------

                if isinstance(chunk, tuple):

                    mode, data = chunk

                    # ------------------------------------
                    # Custom events
                    # ------------------------------------

                    if mode == "custom":

                        event_type = data.get(
                            "type",
                            "custom_event",
                        )

                        yield (
                            f"event: {event_type}\n"
                            f"data: {json.dumps(
                                data,
                                default=str
                            )}\n\n"
                        )

                    # ------------------------------------
                    # Graph state updates
                    # ------------------------------------

                    elif mode == "updates":

                        for node_name, update in data.items():

                            yield (
                                "event: agent_update\n"
                                f"data: {json.dumps({
                                    'application_id': application_id,
                                    'agent': node_name,
                                    'update': update,
                                }, default=str)}\n\n"
                            )

                # ----------------------------------------
                # Fallback for normal update mode
                # ----------------------------------------

                elif isinstance(chunk, dict):

                    for node_name, update in chunk.items():

                        yield (
                            "event: agent_update\n"
                            f"data: {json.dumps({
                                'application_id': application_id,
                                'agent': node_name,
                                'update': update,
                            }, default=str)}\n\n"
                        )

            yield (
                "event: workflow_completed\n"
                f"data: {json.dumps({
                    'application_id': application_id,
                    'status': 'COMPLETED'
                })}\n\n"
            )

        except Exception:

            logger.exception(
                "Workflow failed for application %s",
                application_id,
            )

            yield (
                "event: workflow_error\n"
                f"data: {json.dumps({
                    'message': 'Workflow execution failed'
                })}\n\n"
            )

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )

