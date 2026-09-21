"""A deliberately small set of per-run Tavily controls for the booth demo."""
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class SearchSettings(BaseModel):
    model_config = ConfigDict(extra='forbid')

    search_depth: Literal['basic', 'advanced'] = 'basic'
    max_results: int = Field(default=5, ge=1, le=20)
    time_range: Literal['day', 'week', 'month', 'year'] | None = None
    include_domains: list[str] = Field(default_factory=list, max_length=20)
    exclude_domains: list[str] = Field(default_factory=list, max_length=20)

    @field_validator('include_domains', 'exclude_domains')
    @classmethod
    def normalize_domains(cls, values: list[str]) -> list[str]:
        domains = []
        for value in values:
            domain = value.strip().lower().rstrip('.')
            if len(domain) > 253 or not re.fullmatch(
                r'(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}', domain
            ):
                raise ValueError('Use domain names such as nebius.com, without URLs or paths.')
            if domain not in domains:
                domains.append(domain)
        return domains

    @model_validator(mode='after')
    def reject_conflicting_domains(self):
        if set(self.include_domains) & set(self.exclude_domains):
            raise ValueError('A domain cannot be both included and excluded.')
        return self
