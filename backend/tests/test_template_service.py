import pytest
from app.services.template_service import TemplateService


class TestTemplateRendering:
    """Test template rendering service"""

    def test_template_rendering_with_simple_variables(self):
        """Test rendering template with simple variables"""
        template_body = "Router name: {{ device_name }}"
        parameters = {"device_name": "Router-01"}

        rendered = TemplateService.render(template_body, parameters)
        assert "Router-01" in rendered

    def test_template_rendering_with_loops(self):
        """Test rendering template with Jinja2 loops"""
        template_body = """
        {% for network in networks %}
        Network: {{ network.prefix }}/{{ network.mask }}
        {% endfor %}
        """
        parameters = {
            "networks": [
                {"prefix": "192.168.1.0", "mask": "24"},
                {"prefix": "192.168.2.0", "mask": "24"},
            ]
        }

        rendered = TemplateService.render(template_body, parameters)
        assert "192.168.1.0" in rendered
        assert "192.168.2.0" in rendered

    def test_template_rendering_with_conditionals(self):
        """Test rendering template with conditionals"""
        template_body = """
        {% if enable_ospf %}
        router ospf 1
        {% endif %}
        """
        parameters = {"enable_ospf": True}

        rendered = TemplateService.render(template_body, parameters)
        assert "router ospf" in rendered

    def test_template_rendering_with_filters(self):
        """Test rendering template with Jinja2 filters"""
        template_body = "Interface: {{ interface_name | upper }}"
        parameters = {"interface_name": "gigabitethernet0/0"}

        rendered = TemplateService.render(template_body, parameters)
        assert "GIGABITETHERNET0/0" in rendered

    def test_template_rendering_with_defaults(self):
        """Test rendering template with default values"""
        template_body = "Metric: {{ metric | default(100) }}"
        parameters = {}

        rendered = TemplateService.render(template_body, parameters)
        assert "100" in rendered

    def test_cisco_ospf_template_pattern(self):
        """Test rendering a Cisco OSPF-like template"""
        template_body = """
        !
        router ospf {{ process_id }}
         router-id {{ router_id }}
         {% for network in networks %}
         network {{ network.prefix }} {{ network.mask }} area {{ area }}
         {% endfor %}
        !
        """
        parameters = {
            "process_id": 1,
            "router_id": "10.0.0.1",
            "networks": [
                {"prefix": "192.168.1.0", "mask": "255.255.255.0"},
                {"prefix": "192.168.2.0", "mask": "255.255.255.0"},
            ],
            "area": 0,
        }

        rendered = TemplateService.render(template_body, parameters)
        assert "router ospf 1" in rendered
        assert "router-id 10.0.0.1" in rendered
        assert "192.168.1.0" in rendered
        assert "192.168.2.0" in rendered

    def test_fortinet_ospf_template_pattern(self):
        """Test rendering a Fortinet OSPF-like template"""
        template_body = """
        config router ospf
         set router-id {{ router_id }}
         config network
        {% for network in networks %}
         edit {{ loop.index }}
          set prefix {{ network.prefix }} {{ network.mask }}
          set area {{ area_id }}
         next
        {% endfor %}
         end
        end
        """
        parameters = {
            "router_id": "10.0.0.1",
            "networks": [
                {"prefix": "192.168.1.0", "mask": "255.255.255.0"},
            ],
            "area_id": "0.0.0.0",
        }

        rendered = TemplateService.render(template_body, parameters)
        assert "router-id 10.0.0.1" in rendered
        assert "192.168.1.0" in rendered

    def test_template_schema_validation(self):
        """Test schema validation"""
        schema = {
            "type": "object",
            "required": ["router_id", "process_id"],
            "properties": {
                "router_id": {"type": "string", "format": "ipv4"},
                "process_id": {"type": "integer"},
            },
        }

        # Valid parameters
        valid_params = {
            "router_id": "10.0.0.1",
            "process_id": 1,
        }
        assert TemplateService.validate_parameters(valid_params, schema) is True

    def test_template_schema_validation_fails_on_missing_required(self):
        """Test schema validation fails on missing required parameters"""
        schema = {
            "type": "object",
            "required": ["router_id"],
            "properties": {
                "router_id": {"type": "string", "format": "ipv4"},
            },
        }

        invalid_params = {}
        with pytest.raises(Exception):
            TemplateService.validate_parameters(invalid_params, schema)
