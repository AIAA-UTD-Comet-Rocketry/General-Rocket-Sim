"""
Components collects a
"""

import math
import logging
from typing import Type, List
from xml.etree.ElementTree import Element
from abc import ABC, abstractmethod

COMPONENT_REGISTRY = {}
def register_component(tag_name: str):
    """A decorator to automatically register component classes in the factory."""

    def decorator(cls: Type['XMLComponent']):
        print(f"Registering {tag_name} → {cls}")
        COMPONENT_REGISTRY[tag_name] = cls
        return cls

    return decorator


def component_factory(element: Element, parent) -> 'XMLComponent':
    """Creates a component instance based on the XML element's tag."""
    tag = element.tag
    component_class = COMPONENT_REGISTRY.get(tag)

    print("Component reg at this poitn:")
    print(COMPONENT_REGISTRY)
    print(f"Component we just came across: {tag}")
    print(f"Component class is {component_class}")

    if component_class:
        return component_class(element, parent)

    print(f"No specific class found for tag '{tag}'. Using default Subcomponent.")
    if(tag == "name" or tag == "id"):
        return None
    # Fallback to a generic component if the tag is not recognized.
    return Subcomponent(element, parent)


class XMLComponent(ABC):
    bodyTubeNumbah = 0
    """
    An improved base class for all XML-based components.

    It uses a declarative `_FIELDS` map to automatically parse and assign attributes,
    reducing boilerplate code in subclasses.
    """
    # Define fields to be parsed from XML.
    # Format: ('attribute_name', 'xml_path', type_conversion_function, default_value)
    _FIELDS = [
        ('name', './name', str, lambda e: e.tag),  # Use a lambda for dynamic default
        ('id', './id', str, None),
        ('configid', './configid', str, None),
    ]

    def __init__(self, element: Element, parent):
        if element is None:
            raise ValueError("Cannot initialize XMLComponent with a None element.")
        self.element: Element = element
        self.tag: str = element.tag
        self.parent = parent

        # Automatically parse all fields defined in the class hierarchy
        all_fields = []
        for cls in reversed(self.__class__.__mro__):
            if hasattr(cls, '_FIELDS'):
                all_fields.extend(cls._FIELDS)

        for attr_name, path, converter, default in all_fields:
            print(f"Also the tag is {self.tag} and the element is {self.element} and the path is {path} and the attr name is {attr_name}")
            self._parse_and_set_attr(attr_name, path, converter, default, self.tag)

    def _parse_and_set_attr(self, attr_name, path, converter, default, elemName):
        if(elemName == "point"):
            print("this part works")
            xVal = self.element.get("x")
            yVal = self.element.get("y")
            setattr(self, f"{elemName}_x", float(xVal))
            setattr(self, f"{elemName}_y", float(yVal))
        if(attr_name == "material"):
            print(path)
            actualElement = self.element.find(path)
            if actualElement is None:
                return
            materialDensity = actualElement.attrib.get("density")
            setattr(self, f"{elemName}_density", float(materialDensity))
        if(attr_name == "position"):
            actualElement = self.element.find(path)
            if actualElement is None:
                print(f"Couldn't find attribute! The path was {path}, the actual element name is {elemName}, and the parent is {self.parent}")
                return
            posType = actualElement.attrib.get("type")
            if(posType is not None):
                setattr(self, f"{elemName}_positionType", posType)
        elif(attr_name == "motorconfiguration"):
            actualElement = self.element.find(path)
            isDefault = actualElement.attrib.get("default")
            motorId = actualElement.attrib.get("configid")
            if(isDefault is not None and motorId is not None):
                setattr(self, f"{elemName}_isDefaultMotor", isDefault)
                setattr(self, f"{elemName}_motorIDConfig", motorId)
        elif(attr_name == "motor"):
            actualElement = self.element.find(path)
            id = actualElement.attrib.get("configid")
            if id is not None:
                setattr(self, "id", id)
        elif(elemName == "bodytube"):
            if(path != "./configid" and path != "./innerradius" and path != "./length" and path != "./outerradius" and path != "./overridemass"):
                print(f"Bodytube path is {path}, attribute name is {attr_name}")
                actualElement = self.element.find(path)
                id = actualElement.attrib.get("id")

                if(attr_name == "material"):
                    density = actualElement.attrib.get("density")
                    setattr(self, f"bbodyTube_density", float(density))

                setattr(self, f"bbodyTube_{id}_Number", XMLComponent.bodyTubeNumbah)
                XMLComponent.bodyTubeNumbah += 1
        elif(elemName == "trapezoidfinset"):
            parentId = self.parent.get("id")            
            if parentId is not None:
                setattr(self, "finsParentId", parentId)
        elif(elemName == "tubecoupler"):
            if(attr_name == "material"):
                actualElement = self.element.find(path)
                density = actualElement.attrib.get("density")
                setattr(self, f"coupler_density", float(density))

        """Finds text in XML, converts it, and sets it as an attribute."""
        raw_value = self.element.findtext(path)
        if raw_value is not None:
            try:
                value = converter(raw_value)
            except (ValueError, TypeError) as e:
                logging.error(
                    f"Could not convert value '{raw_value}' for '{attr_name}' using {converter.__name__}. Error: {e}")
                value = default() if callable(default) else default
        else:
            value = default(self.element) if callable(default) else default

        setattr(self, attr_name, value)

    def findall(self, path: str) -> List[Element]:
        """Convenience wrapper for element.findall."""
        return self.element.findall(path)
    
    @abstractmethod
    def getDictVals(self, element, parent) -> dict:
        pass

    @staticmethod
    def get_float(value_str: str) -> float:
        """Robustly converts a string to a float, handling 'auto' values."""
        if value_str is None:
            return 0.0
        clean_str = value_str.strip().lower()
        # Handle the auto values so they don't break the entire conversion
        if clean_str.startswith('auto'):
            clean_str = clean_str.replace('auto', '').strip()
            if not clean_str:
                return 0.0
        return float(clean_str)

    @staticmethod
    def get_bool(value_str: str) -> bool:
        """Converts a string to a boolean."""
        if value_str is None:
            return False
        return value_str.strip().lower() in ['true', 'yes', '1']

@register_component('subcomponent')
class Subcomponent(XMLComponent):
    """"
    Subcomponents enables shared functionality for all components - such as length, radius, material, etc
    """
    _FIELDS = [
        ('length', './length', XMLComponent.get_float, 0.0),
        ('radius', './radius', XMLComponent.get_float, 0.0),
        ('position', './position', XMLComponent.get_float, 0.0),
        ('material', './material', str, 'Unknown'),
        ('thickness', './thickness', XMLComponent.get_float, 0.0),
        ('outerradius', './outerradius', XMLComponent.get_float, 0.0),
        ('innerradius', './innerradius', XMLComponent.get_float, 0.0),
    ]

    def __init__(self, element: Element, parent):
        super().__init__(element, parent)
        self.subcomponents: List[XMLComponent] = [
            component_factory(e, element) for e in self.findall('./subcomponents/*')
        ]

        self.finpoints: List[XMLComponent] = [
            component_factory(e, element) for e in self.findall('./finpoints/*')
        ]

    def getDictVals(self, element, parent) -> dict:
        self.trueParent = parent
        self.rocketpyElems = {}
        
        for stage in self.subcomponents:
            if stage is None:
                print(f"THEY THIS ELEMENT DOESN'T EXIST! IT IS: {stage}")
            else:
                print(f"Element is: {stage.element}")
                self.rocketpyElems.update(stage.getDictVals(stage.element, self))

        return self.rocketpyElems
    
@register_component('bulkhead')
class Bulkhead(Subcomponent):
    _FIELDS = [
        ('id', './id', str, 'none'),
        ('instancecount', './instancecount', int, 1),
        ('instanceseparation', './instanceseparation', XMLComponent.get_float, 0.0),
        ('axialoffset', './axialoffset', XMLComponent.get_float, 0.0),
        ('position', './position', XMLComponent.get_float, 0.0),
        ('overridemass', './overridemass', XMLComponent.get_float, 0.0),
        ('overridesubcomponentsmass', './overridesubcomponentsmass', XMLComponent.get_bool, False),
        ('material', './material', str, 'Unknown'),
        ('length', './length', XMLComponent.get_float, 0.0),
        ('radialposition', './radialposition', XMLComponent.get_float, 0.0),
        ('radialdirection', './radialdirection', XMLComponent.get_float, 0.0),
        ('outerradius', './outerradius', XMLComponent.get_float, 0.0),
    ]

    def getDictVals(self, element, parent) -> dict:
        self.trueParent = parent
        print("bulkhead density:")
        print(self.bulkhead_density)


        if(self.outerradius == 0):
            nextParent = self
            while(True):
                nextParent = nextParent.trueParent
                if(nextParent is None):
                    print("mission failed, we'll get em next time")
                    break

                radius = getattr(nextParent, "innerradius", None)

                if(radius is not None and radius != 0):
                    self.outerradius = radius
                    break

        print("outer radius bulkhead:")
        print(self.outerradius)

        altMass = math.pi * (self.outerradius ** 2) * self.length * self.bulkhead_density
        
        self.rocketpyElems = {
            f"bulkhead_{self.id}_mass": self.overridemass if self.overridemass != 0 else altMass,
        }
        
        for stage in self.subcomponents:
            if stage is None:
                print(f"THEY THIS ELEMENT DOESN'T EXIST! IT IS: {stage}")
            else:
                print(f"Element is: {stage.element}")
                self.rocketpyElems.update(stage.getDictVals(stage.element, self))


        return self.rocketpyElems

@register_component('shockcord')
class ShockCord(Subcomponent):
    _FIELDS = [
        ('id', './id', str, 'none'),
        ('axialoffset', './axialoffset', XMLComponent.get_float, 0.0),
        ('position', './position', XMLComponent.get_float, 0.0),
        ('overridemass', './overridemass', XMLComponent.get_float, 0.0),
        ('overridesubcomponentsmass', './overridesubcomponentsmass', XMLComponent.get_bool, False),
        ('packedlength', './packedlength', XMLComponent.get_float, 0.0),
        ('packedradius', './packedradius', XMLComponent.get_float, 0.0),
        ('radialposition', './radialposition', XMLComponent.get_float, 0.0),
        ('radialdirection', './radialdirection', XMLComponent.get_float, 0.0),
        ('cordlength', './cordlength', XMLComponent.get_float, 0.0),
        ('material', './material', str, 'Unknown'),
    ]

    def getDictVals(self, element, parent) -> dict:
        self.trueParent = parent
        self.rocketpyElems = {
            f"shockCord_{self.id}_mass": self.overridemass
        }
        
        for stage in self.subcomponents:
            if stage is None:
                print(f"THEY THIS ELEMENT DOESN'T EXIST! IT IS: {stage}")
            else:
                print(f"Element is: {stage.element}")
                self.rocketpyElems.update(stage.getDictVals(stage.element, self))

        return self.rocketpyElems

@register_component('tubecoupler')
class TubeCoupler(Subcomponent):
    _FIELDS = [
        ('axialoffset', './axialoffset', XMLComponent.get_float, 0.0),
        ('position', './position', XMLComponent.get_float, 0.0),
        ('overridemass', './overridemass', XMLComponent.get_float, 0.0),
        ('overridesubcomponentsmass', './overridesubcomponentsmass', XMLComponent.get_bool, False),
        ('material', './material', str, 'Unknown'),
        ('length', './length', XMLComponent.get_float, 0.0),
        ('radialposition', './radialposition', XMLComponent.get_float, 0.0),
        ('radialdirection', './radialdirection', XMLComponent.get_float, 0.0),
        ('outerradius', './outerradius', XMLComponent.get_float, 0.0),
        ('thickness', './thickness', XMLComponent.get_float, 0.0),
        ('id', './id', str, 'none'),
    ]


    def getDictVals(self, element, parent) -> dict:
        self.trueParent = parent
        density = int(float(self.coupler_density))

        if(self.outerradius == 0):
            nextParent = self
            while(True):
                nextParent = nextParent.trueParent
                if(nextParent is None):
                    print("mission failed, we'll get em next time")
                    break

                radius = getattr(nextParent, "innerradius", None)

                if(radius is not None and radius != 0):
                    self.outerradius = radius
                    break

        self.innerradius = self.outerradius - self.thickness

        alt_mass = density * math.pi * self.length * (self.outerradius ** 2 - (self.innerradius) ** 2)

        self.rocketpyElems = {
            f"coupler_{self.id}_mass": self.overridemass,
            f"coupler_{self.id}_altMass": alt_mass if self.overridemass == 0 else 0
        }
        
        for stage in self.subcomponents:
            if stage is None:
                print(f"THEY THIS ELEMENT DOESN'T EXIST! IT IS: {stage}")
            else:
                print(f"Element is: {stage.element}")
                self.rocketpyElems.update(stage.getDictVals(stage.element, self))

        return self.rocketpyElems

@register_component('parachute')
class Parachute(Subcomponent):
    _FIELDS = [
        ('id', './id', str, 'none'),
        ('axialoffset', './axialoffset', XMLComponent.get_float, 0.0),
        ('position', './position', XMLComponent.get_float, 0.0),
        ('overridemass', './overridemass', XMLComponent.get_float, 0.0),
        ('overridesubcomponentsmass', './overridesubcomponentsmass', XMLComponent.get_bool, False),
        ('packedlength', './packedlength', XMLComponent.get_float, 0.0),
        ('packedradius', './packedradius', XMLComponent.get_float, 0.0),
        ('radialposition', './radialposition', XMLComponent.get_float, 0.0),
        ('radialdirection', './radialdirection', XMLComponent.get_float, 0.0),
        ('cd', './cd', XMLComponent.get_float, 0.0),
        ('material', './material', str, 'Unknown'),
        ('deployevent', './deployevent', str, 'ejection'),
        ('deployaltitude', './deployaltitude', XMLComponent.get_float, 0.0),
        ('deploydelay', './deploydelay', XMLComponent.get_float, 0.0),
        ('diameter', './diameter', XMLComponent.get_float, 0.0),
        ('linecount', './linecount', int, 0),
        ('linelength', './linelength', XMLComponent.get_float, 0.0),
        ('linematerial', './linematerial', str, 'Unknown'),
    ]

    def getDictVals(self, element, parent) -> dict:
        self.trueParent = parent
        triggerVal = None
        if(self.deployevent == "ejection" or self.deployevent == "apogee"):
            triggerVal = "apogee"
        elif(self.deployevent == "altitude"):
            triggerVal = self.deployaltitude

        self.rocketpyElems = {
            f"parachute_{self.id}_cd": self.cd,
            f"parachute_{self.id}_trigger": triggerVal,
            f"parachute_{self.id}_lag": self.deploydelay,
            f"parachute_{self.id}_mass": self.overridemass
        }
        
        for stage in self.subcomponents:
            if stage is None:
                print(f"THEY THIS ELEMENT DOESN'T EXIST! IT IS: {stage}")
            else:
                print(f"Element is: {stage.element}")
                self.rocketpyElems.update(stage.getDictVals(stage.element, self))

        return self.rocketpyElems
    

@register_component('railbutton')
class RailButton(Subcomponent):
    _FIELDS = [
        ('instancecount', './instancecount', int, 1),
        ('instanceseparation', './instanceseparation', XMLComponent.get_float, 0.0),
        ('angleoffset', './angleoffset', XMLComponent.get_float, 0.0),
        ('axialoffset', './axialoffset', XMLComponent.get_float, 0.0),
        ('position', './position', XMLComponent.get_float, 0.0),
        ('overridemass', './overridemass', XMLComponent.get_float, 0.0),
        ('overridesubcomponentsmass', './overridesubcomponentsmass', XMLComponent.get_bool, False),
        ('finish', './finish', str, 'smooth'),
        ('material', './material', str, 'Unknown'),
        ('outerdiameter', './outerdiameter', XMLComponent.get_float, 0.0),
        ('innerdiameter', './innerdiameter', XMLComponent.get_float, 0.0),
        ('height', './height', XMLComponent.get_float, 0.0),
        ('baseheight', './baseheight', XMLComponent.get_float, 0.0),
        ('flangeheight', './flangeheight', XMLComponent.get_float, 0.0),
        ('screwheight', './screwheight', XMLComponent.get_float, 0.0),
        ('rail_id', './id', str, "-1"),
    ]

    def getDictVals(self, element, parent) -> dict:
        self.trueParent = parent
        print("Hello railbutton here")
        print(f"parent is {self.parent}")

        railPos = self.position

        if(f"rail_{self.rail_id}_positionType" == "top"):
            railPos = self.parent.position + self.position

        self.rocketpyElems = {
            f"rail_{self.rail_id}_position": railPos,
            f"rail_{self.rail_id}_positionType": self.railbutton_positionType,
            f"rail_{self.rail_id}_angle": self.angleoffset,
            f"rail_{self.rail_id}_mass": self.overridemass,
            f"rail_{self.rail_id}_count": self.instancecount,
            f"rail_{self.rail_id}_separation": self.instanceseparation
        }
        
        for stage in self.subcomponents:
            if stage is None:
                print(f"THEY THIS ELEMENT DOESN'T EXIST! IT IS: {stage}")
            else:
                print(f"Element is: {stage.element}")
                self.rocketpyElems.update(stage.getDictVals(stage.element, self))

        return self.rocketpyElems

    
@register_component('motorconfiguration')
class MotorConfig(Subcomponent):
    _FIELDS = [
        ('configid', './configid', str, "None"),
    ]

    def getDictVals(self, element, parent) -> dict:        
        self.trueParent = parent
        if hasattr(self, "motorconfiguration_isDefaultMotor"):
            return {
                "motor_config_id": self.motorconfiguration_motorIDConfig,
            }
        else:
            return {}
        
@register_component('masscomponent')
class MassComponent(Subcomponent):
    _FIELDS = [
        ('id', './id', str, "-1"),
        ('axialoffset', './axialoffset', XMLComponent.get_float, 0.0),
        ('position', './position', XMLComponent.get_float, 0.0),
        ('overridemass', './overridemass', XMLComponent.get_float, 0.0),
        ('overridesubcomponentsmass', './overridesubcomponentsmass', XMLComponent.get_bool, False),
        ('packedlength', './packedlength', XMLComponent.get_float, 0.0),
        ('packedradius', './packedradius', XMLComponent.get_float, 0.0),
        ('radialposition', './radialposition', XMLComponent.get_float, 0.0),
        ('radialdirection', './radialdirection', XMLComponent.get_float, 0.0),
        ('mass', './mass', XMLComponent.get_float, 0.0),
        ('masscomponenttype', './masscomponenttype', str, 'masscomponent'),
    ]

    def getDictVals(self, element, parent) -> dict:
        self.trueParent = parent
        self.rocketpyElems = {
            f"addedMass_{self.id}": self.mass,
        }
        
        for stage in self.subcomponents:
            if stage is None:
                print(f"THEY THIS ELEMENT DOESN'T EXIST! IT IS: {stage}")
            else:
                print(f"Element is: {stage.element}")
                self.rocketpyElems.update(stage.getDictVals(stage.element, self))

        return self.rocketpyElems

@register_component('innertube')
class InnerTube(Subcomponent):
    _FIELDS = [
        ('id', './id', str, "-1"),
        ('axialoffset', './axialoffset', XMLComponent.get_float, 0.0),
        ('position', './position', XMLComponent.get_float, 0.0),
        ('overridemass', './overridemass', XMLComponent.get_float, 0.0),
        ('overridesubcomponentsmass', './overridesubcomponentsmass', XMLComponent.get_bool, False),
        ('material', './material', str, 'Unknown'),
        ('length', './length', XMLComponent.get_float, 0.0),
        ('radialposition', './radialposition', XMLComponent.get_float, 0.0),
        ('radialdirection', './radialdirection', XMLComponent.get_float, 0.0),
        ('outerradius', './outerradius', XMLComponent.get_float, 0.0),
        ('thickness', './thickness', XMLComponent.get_float, 0.0),
        ('clusterconfiguration', './clusterconfiguration', str, 'single'),
        ('clusterscale', './clusterscale', XMLComponent.get_float, 1.0),
        ('clusterrotation', './clusterrotation', XMLComponent.get_float, 0.0),
    ]

    def getDictVals(self, element, parent) -> dict:
        self.trueParent = parent
        self.rocketpyElems = {
                f"innerTube_{self.id}_mass": self.overridemass
            }
        
        for stage in self.subcomponents:
            if stage is None:
                print(f"THEY THIS ELEMENT DOESN'T EXIST! IT IS: {stage}")
            else:
                print(f"Element is: {stage.element}")
                self.rocketpyElems.update(stage.getDictVals(stage.element, self))

        return self.rocketpyElems

@register_component('trapezoidfinset')
class TrapezoidFinSet(Subcomponent):
    _FIELDS = [
        ('instancecount', './instancecount', int, 1),
        ('fincount', './fincount', int, 0),
        ('radiusoffset', './radiusoffset', XMLComponent.get_float, 0.0),
        ('angleoffset', './angleoffset', XMLComponent.get_float, 0.0),
        ('rotation', './rotation', XMLComponent.get_float, 0.0),
        ('axialoffset', './axialoffset', XMLComponent.get_float, 0.0),
        ('position', './position', XMLComponent.get_float, 0.0),
        ('overridemass', './overridemass', XMLComponent.get_float, 0.0),
        ('overridesubcomponentsmass', './overridesubcomponentsmass', XMLComponent.get_bool, False),
        ('finish', './finish', str, 'smooth'),
        ('material', './material', str, 'Unknown'),
        ('thickness', './thickness', XMLComponent.get_float, 0.0),
        ('crosssection', './crosssection', str, 'square'),
        ('cant', './cant', XMLComponent.get_float, 0.0),
        ('tabheight', './tabheight', XMLComponent.get_float, 0.0),
        ('tablength', './tablength', XMLComponent.get_float, 0.0),
        ('tabposition', './tabposition', XMLComponent.get_float, 0.0),
        ('filletradius', './filletradius', XMLComponent.get_float, 0.0),
        ('filletmaterial', './filletmaterial', str, 'Unknown'),
        ('rootchord', './rootchord', XMLComponent.get_float, 0.0),
        ('tipchord', './tipchord', XMLComponent.get_float, 0.0),
        ('sweeplength', './sweeplength', XMLComponent.get_float, 0.0),
        ('height', './height', XMLComponent.get_float, 0.0),
    ]

    def getDictVals(self, element, parent) -> dict:
        self.trueParent = parent
        print(f"Alright, the value is {self.trapezoidfinset_positionType}")

        if(self.mass == 0):
            raise ValueError("fin mass for trapezoidal fins doesn't exist yet")

        self.rocketpyElems = {
            "fin_sweep_length": self.sweeplength,
            "fin_cant_angle": self.cant,
            "fin_span": self.height,
            "fin_position": self.position,
            "num_fins": self.fincount,
            "root_chord": self.rootchord,
            "tip_chord": self.tipchord,
            "fin_height": self.height,
            "fin_position_version": self.trapezoidfinset_positionType,
            "fin_mass": self.overridemass,
            "fin_type": "trapezoidal"
        }
        
        for stage in self.subcomponents:
            if stage is None:
                print(f"THEY THIS ELEMENT DOESN'T EXIST! IT IS: {stage}")
            else:
                print(f"Element is: {stage.element}")
                self.rocketpyElems.update(stage.getDictVals(stage.element, self))

        return self.rocketpyElems

@register_component('freeformfinset')
class FreeformFinSet(Subcomponent):
    _FIELDS = [
        ('instancecount', './instancecount', int, 1),
        ('fincount', './fincount', int, 0),
        ('position', './position', XMLComponent.get_float, 0.0),
        ('thickness', './thickness', XMLComponent.get_float, 0.0),
        ('material', './material', str, 'Unknown'),
        ('tabheight', './tabheight', XMLComponent.get_float, 0.0),
        ('tablength', './tablength', XMLComponent.get_float, 0.0),
    ]

    def calculate_mass(self, points, thickness, density, num_fins, tab_height=0, tab_length=0):

        # Calculate fin planform area using the shoelace formula
        fin_area = 0.0

        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]

            fin_area += x1 * y2 - x2 * y1

        fin_area = abs(fin_area) / 2

        # Additional rectangular tab area
        tab_area = tab_height * tab_length

        # Total volume and mass
        area_per_fin = fin_area + tab_area
        volume_per_fin = area_per_fin * thickness

        total_volume = volume_per_fin * num_fins

        return total_volume * density

    def getDictVals(self, element, parent) -> dict:
        self.trueParent = parent
        print(f"Alright, the value is {self.freeformfinset_positionType}")


        self.points = []

        for finpoint in self.finpoints:
            self.points.append([finpoint.point_x, finpoint.point_y])

        print(self.points)


        altMass = self.calculate_mass(self.points, self.thickness, self.freeformfinset_density, self.fincount, self.tabheight, self.tablength)

        self.rocketpyElems = {
            "fin_position": self.position,
            "num_fins": self.fincount,
            "fin_type": "freeform",
            "fin_position_version": self.freeformfinset_positionType,
            "fin_mass": altMass,
            "fin_points": self.points
        }

        print(f"the number of finpoints is {len(self.finpoints)}")
        
        for stage in self.subcomponents:
            if stage is None:
                print(f"THEY THIS ELEMENT DOESN'T EXIST! IT IS: {stage}")
            else:
                print(f"Element is: {stage.element}")
                self.rocketpyElems.update(stage.getDictVals(stage.element, self))

        return self.rocketpyElems

@register_component('point')
class FinPoint(Subcomponent):
    _FIELDS = [
    ]

@register_component('centeringring')
class CenteringRing(Subcomponent):
    _FIELDS = [
        ('id', './id', str, "-1"),
        ('instancecount', './instancecount', int, 1),
        ('instanceseparation', './instanceseparation', XMLComponent.get_float, 0.0),
        ('axialoffset', './axialoffset', XMLComponent.get_float, 0.0),
        ('position', './position', XMLComponent.get_float, 0.0),
        ('overridemass', './overridemass', XMLComponent.get_float, 0.0),
        ('overridesubcomponentsmass', './overridesubcomponentsmass', XMLComponent.get_bool, False),
        ('material', './material', str, 'Unknown'),
        ('length', './length', XMLComponent.get_float, 0.0),
        ('radialposition', './radialposition', XMLComponent.get_float, 0.0),
        ('radialdirection', './radialdirection', XMLComponent.get_float, 0.0),
        ('outerradius', './outerradius', XMLComponent.get_float, 0.0),
        ('innerradius', './innerradius', XMLComponent.get_float, 0.0),
    ]

    def getDictVals(self, element, parent) -> dict:
        self.trueParent = parent

        if(self.outerradius == 0):
            nextParent = self
            while(True):
                nextParent = nextParent.trueParent
                if(nextParent is None):
                    print("mission failed, we'll get em next time")
                    break

                radius = getattr(nextParent, "innerradius", None)

                if(radius is not None and radius != 0):
                    print(f"ok radius we got for inner was {radius}")
                    self.outerradius = radius
                    break


        print("Outer radius:", self.outerradius)
        print("Inner radius:", self.innerradius)
        print("Length:", self.length)
        print("Density:", self.centeringring_density)

        altMass = math.pi * self.centeringring_density * self.length * (self.outerradius ** 2 - self.innerradius ** 2)
        
        self.rocketpyElems = {
            f"centeringRing_{self.id}_mass": self.overridemass if self.overridemass != 0 else altMass
        }    
        
        for stage in self.subcomponents:
            if stage is None:
                print(f"THEY THIS ELEMENT DOESN'T EXIST! IT IS: {stage}")
            else:
                print(f"Element is: {stage.element}")
                self.rocketpyElems.update(stage.getDictVals(stage.element, self))

        return self.rocketpyElems


@register_component('transition')
class Bottail(Subcomponent):
    _FIELDS = [
        ('id', './id', str, "-1"),
        ('length', './length', XMLComponent.get_float, 0.0),
        ('foreradius', './foreradius', XMLComponent.get_float, 0.0),
        ('aftradius', './aftradius', XMLComponent.get_float, 0.0)
    ]

    def getDictVals(self, element, parent) -> dict:
        self.trueParent = parent
        self.rocketpyElems = {
            "boattail_length": self.length,
            "boattail_bottom_radius": self.aftradius
        } 
        
        for stage in self.subcomponents:
            if stage is None:
                print(f"THEY THIS ELEMENT DOESN'T EXIST! IT IS: {stage}")
            else:
                print(f"Element is: {stage.element}")
                self.rocketpyElems.update(stage.getDictVals(stage.element, self))

        return self.rocketpyElems