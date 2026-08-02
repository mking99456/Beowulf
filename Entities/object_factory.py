from Entities.Avatar import InGameObject, Geometry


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
    width=25,
    height=25,
    color="yellow",
):
    return InGameObject(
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