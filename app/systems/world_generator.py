from __future__ import annotations

import random
from typing import List

from app.models.entities import Location, WorldState
from app.models.enums import LocationType
from app.services.content_loader import ContentLoader

class WorldGenerator:
    def __init__(self, loader: ContentLoader) -> None:
        self.loader = loader
        self.content = loader.load_world_content()

    def generate_world(self) -> WorldState:
        region_name = random.choice(self.content["region_names"])

        locations: dict[str, Location] = {}

        #Create locations
        towns = self._create_locations(
            self.content["town_names"], LocationType.TOWN, count=2
        )
        roads = self._create_locations(
            self.content["road_names"], LocationType.ROAD, count=2
        )
        wilderness = self._create_locations(
            self.content["wilderness_names"], LocationType.WILDERNESS, count=2
        )
        dungeons = self._create_locations(
            self.content["dungeon_names"], LocationType.DUNGEON, count=1
        )

        all_locations = towns + roads + wilderness + dungeons

        #Assign IDs and store
        for idx, loc in enumerate(all_locations):
            loc.location_id = f"loc_{idx}"
            locations[loc.location_id] = loc
        
        #Connect locations
        self._connect_locations(locations)

        #Mark first town as discovered + start
        start_location = towns[0]
        start_location.discovered = True

        world = WorldState(
            region_name=region_name,
            locations=locations,
        )

        return world
    
    def _create_locations(
            self,
            names: List[str],
            loc_type: LocationType,
            count: int,
    ) -> List[Location]:
        selected = random.sample(names, k=min(count, len(names)))
        result: List[Location] = []

        for name in selected:
            loc = Location(
                location_id="",
                name=name,
                location_type=loc_type,
                description=f"You arrive at {name}",
                danger_level=random.randint(1,5),
            )
            result.append(loc)

        return result
    
    def _connect_locations(self, locations: dict[str, Location]) -> None:
        ids = list(locations.keys())

        #Ensure basic connectivity (chain)
        for i in range(len(ids) - 1):
            a = locations[ids[i]]
            b = locations[ids[i + 1]]
            self._link(a, b)

        #add some random extra connections
        for _ in range(len(ids)):
            a_id, b_id = random.sample(ids, 2)
            self._link(locations[a_id], locations[b_id])

    def _link(self, a: Location, b: Location) -> None:
        if b.location_id not in a.neighbors:
            a.neighbors.append(b.location_id)
        if a.location_id not in b.neighbors:
            b.neighbors.append(a.location_id)
        