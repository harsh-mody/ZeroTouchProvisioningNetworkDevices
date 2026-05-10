from jinja2 import Environment, StrictUndefined
import jsonschema
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import ConfigTemplate


class TemplateService:
    @staticmethod
    def render_template(template_body: str, parameters: dict) -> str:
        """Render Jinja2 template with strict undefined - fail fast on missing vars"""
        env = Environment(undefined=StrictUndefined)
        template = env.from_string(template_body)
        return template.render(**parameters)

    @staticmethod
    def validate_parameters(schema: dict, parameters: dict) -> bool:
        """Validate parameters against JSON Schema"""
        try:
            jsonschema.validate(parameters, schema)
            return True
        except jsonschema.ValidationError:
            return False

    @staticmethod
    async def get_template_by_id(
        session: AsyncSession, template_id: str
    ) -> ConfigTemplate:
        """Fetch template by ID"""
        stmt = select(ConfigTemplate).where(ConfigTemplate.id == template_id)
        result = await session.execute(stmt)
        return result.scalar_one_or_none()

    @staticmethod
    async def list_templates(
        session: AsyncSession, tenant_id: str, vendor: str = None
    ) -> list[ConfigTemplate]:
        """List templates, optionally filtered by vendor"""
        stmt = select(ConfigTemplate).where(
            (ConfigTemplate.tenant_id == tenant_id) &
            (ConfigTemplate.deleted_at == None)
        )
        if vendor:
            stmt = stmt.where(ConfigTemplate.vendor == vendor)
        result = await session.execute(stmt)
        return result.scalars().all()
