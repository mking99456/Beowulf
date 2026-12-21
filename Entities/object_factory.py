from Entities.Avatar import InGameObject, Geometry
from Config.item_assets import load_collectible_image


def make_platform(
    name,
    position,
    *,
    width=300,
    height=30,
    color="gray",
    restitution=None,
):
    return InGameObject(
        name=name,
        position=position,
        geometry=Geometry(
            shape_type="rectangle",
            width=width,
            height=height,
            color=color,
        ),
        kind="platform",
        restitution=restitution,
    )


def make_collectible(
    name,
    position,
    *,
    collectible_id=None,
    width=None,
    height=None,
    color="yellow",
):
    """
    Create either:

      - a legacy geometric collectible, if collectible_id is None
      - an image-backed collectible, if collectible_id is supplied
    """

    if collectible_id is None:
        width = 25 if width is None else width
        height = 25 if height is None else height

        collectible = InGameObject(
            name=name,
            position=position,
            geometry=Geometry(
                shape_type="circle",
                width=width,
                height=height,
                color=color,
            ),
            kind="collectible",
        )

        collectible.item_id = None

        return collectible

    source_image, art_spec = (
        load_collectible_image(
            collectible_id
        )
    )

    default_width, default_height = (
        art_spec.default_size
    )

    width = (
        default_width
        if width is None
        else width
    )

    height = (
        default_height
        if height is None
        else height
    )

    collectible = InGameObject(
        name=name,
        position=position,
        geometry=Geometry(
            shape_type="rectangle",
            width=width,
            height=height,
            image=source_image,
        ),
        kind="collectible",
    )

    # This will be useful later when inventory/save logic needs
    # stable item types rather than display names.
    collectible.item_id = collectible_id

    return collectible

#For specific collectibles, make refactoring easier:
def make_chicken_wing(
    name,
    position,
    *,
    width=20,
    height=40,
):
    return make_collectible(
        name=name,
        position=position,
        collectible_id="chicken_wing",
        width=width,
        height=height,
    )

def make_safe_zone(
    name,
    position,
    *,
    width=100,
    height=100,
    color="green",
):
    return InGameObject(
        name=name,
        position=position,
        geometry=Geometry(
            shape_type="rectangle",
            width=width,
            height=height,
            color=color,
        ),
        kind="safe_zone",
    )


def make_hazard(
    name,
    position,
    *,
    width=100,
    height=40,
    color="brown",
):
    return InGameObject(
        name=name,
        position=position,
        geometry=Geometry(
            shape_type="rectangle",
            width=width,
            height=height,
            color=color,
        ),
        kind="hazard",
    )