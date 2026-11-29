"""
NoseCone functionality for generic nosecones. Each shape of nosecone may extend this one if it needs
to read completely different fields
"""

from .components import XMLComponent, component_factory, register_component, Subcomponent


@register_component('nosecone')
class NoseCone(Subcomponent):
    """
    NoseCone Subcomponent from OpenRocket, created when a nosecone xml element is found
    """
    _FIELDS = [
        ('shape', './/shape', str, 'ogive'),
        ('length', './/length', XMLComponent.get_float, 0),
        ('mass', './/overridemass', XMLComponent.get_float, 0)
    ]

    def getDictVals(self, element, parent) -> dict:        
        self.rocketpyElems = {
            "nose_cone_type": self.shape,
            "nose_cone_length": self.length,
            "nose_mass": self.mass
        }
        
        for stage in self.subcomponents:
            if stage is None:
                print(f"THEY THIS ELEMENT DOESN'T EXIST! IT IS: {stage}")
            else:
                print(f"Element is: {stage.element}")
                self.rocketpyElems.update(stage.getDictVals(stage.element, self))

        return self.rocketpyElems
