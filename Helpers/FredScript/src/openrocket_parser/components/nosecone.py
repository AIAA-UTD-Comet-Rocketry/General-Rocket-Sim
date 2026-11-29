"""
NoseCone functionality for generic nosecones. Each shape of nosecone may extend this one if it needs
to read completely different fields
"""

from .components import XMLComponent, component_factory, register_component, Subcomponent
import math
from scipy.integrate import quad

@register_component('nosecone')
class NoseCone(Subcomponent):
    """
    NoseCone Subcomponent from OpenRocket, created when a nosecone xml element is found
    """
    _FIELDS = [
        ('shape', './/shape', str, 'ogive'),
        ('length', './/length', XMLComponent.get_float, 0),
        ('mass', './/overridemass', XMLComponent.get_float, 0),
        ('radius', './/aftradius', XMLComponent.get_float, 0),
        ('thickness', './/thickness', XMLComponent.get_float, 0)
    ]

    def getDictVals(self, element, parent) -> dict:        
        self.trueParent = parent

        altMass = 0

        if(self.mass == 0):
            if(self.shape == "haack"):
                L = self.length
                R = self.radius
                t = self.thickness
                density = self.nosecone_density

                def radius(x):
                    theta = math.acos(1 - 2*x/L)
                    return (R / math.sqrt(math.pi)) * math.sqrt(
                        theta - math.sin(2*theta)/2
                    )

                surface_integral, _ = quad(radius, 0, L)

                volume = 2 * math.pi * t * surface_integral
                altMass = volume * density
            else:
                raise ValueError("nosecone incorrect")

        self.rocketpyElems = {
            "nose_cone_type": self.shape,
            "nose_cone_length": self.length,
            "nose_mass": self.mass if self.mass != 0 else altMass
        }

        
        for stage in self.subcomponents:
            if stage is None:
                print(f"THEY THIS ELEMENT DOESN'T EXIST! IT IS: {stage}")
            else:
                print(f"Element is: {stage.element}")
                self.rocketpyElems.update(stage.getDictVals(stage.element, self))

        return self.rocketpyElems
