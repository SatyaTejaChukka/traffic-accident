from app import create_app
from app.utils import get_logger

logger = get_logger(__name__)

app = create_app()

logger.info("FastAPI app created. Ready to be served by Uvicorn.")
