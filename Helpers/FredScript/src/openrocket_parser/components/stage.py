"""
Stage Component related functionality
"""

from typing import List
from xml.etree.ElementTree import Element

from .components import Subcomponent, register_component, XMLComponent, component_factory


@register_component('stage')
class Stage(Subcomponent):
    """
    Stage component, created after the stage components in the xml
    """
    def __init__(self, element: Element, parent):
        super().__init__(element, parent)
        self.subcomponents: List[XMLComponent] = [
            component_factory(e, element) for e in self.findall('./subcomponents/*')
        ]