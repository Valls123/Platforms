import arcade
from pytmx import load_pygame

SCREEN_WIDTH = 768
SCREEN_HEIGHT = 450
SCREEN_TITLE = "Ladders Runner"
TILE_SCALING = 0.5
GRAVITY = 0.5
PLAYER_SPEED = 6
LADDER_SPEED = 3

GROUND_LAYER = "Ground"
PLATFORMS_LAYER = "Platforms"
WALLS_LAYER = "Walls"
LADDERS_LAYER = "Ladders"
ITEMS_LAYER = "Items"


class MovingPlatform(arcade.Sprite):
    def __init__(self, texture, scale, min_y, max_y, speed):
        super().__init__(scale=scale)
        self.texture = texture
        self.min_y = min_y
        self.max_y = max_y
        self.speed = speed
        self.direction = 1

    def update(self):
        self.center_y += self.speed * self.direction

        if self.center_y > self.max_y:
            self.center_y = self.max_y
            self.direction = -1
        elif self.center_y < self.min_y:
            self.center_y = self.min_y
            self.direction = 1


class MyGame(arcade.Window):
    def __init__(self, width, height, title):
        super().__init__(width, height, title)
        arcade.set_background_color(arcade.color.SPANISH_SKY_BLUE)

        self.player_list = None
        self.wall_list = None
        self.ground_list = None
        self.platform_list = None
        self.player_sprite = None
        self.physics_engine = None
        self.tmx_data = None

    def setup(self):
        self.player_list = arcade.SpriteList()
        self.wall_list = arcade.SpriteList()
        self.ground_list = arcade.SpriteList()
        self.platform_list = arcade.SpriteList()

        try:
            self.tmx_data = load_pygame("level.tmx")
            tile_width = self.tmx_data.tilewidth
            tile_height = self.tmx_data.tileheight

            ground_layer = self.tmx_data.get_layer_by_name(GROUND_LAYER)
            if ground_layer:
                for x, y, image in ground_layer.tiles():
                    sprite = arcade.Sprite()
                    sprite.center_x = x * tile_width + tile_width // 2
                    sprite.center_y = y * tile_height + tile_height // 2
                    sprite.texture = arcade.Texture(str(id(image)), image)
                    self.ground_list.append(sprite)

            walls_layer = self.tmx_data.get_layer_by_name(WALLS_LAYER)
            if walls_layer:
                for x, y, image in walls_layer.tiles():
                    sprite = arcade.Sprite()
                    sprite.center_x = x * tile_width + tile_width // 2
                    sprite.center_y = y * tile_height + tile_height // 2
                    sprite.texture = arcade.Texture(str(id(image)), image)
                    self.wall_list.append(sprite)

            platforms_layer = self.tmx_data.get_layer_by_name(PLATFORMS_LAYER)
            if platforms_layer:
                for x, y, image in platforms_layer.tiles():
                    props = self.tmx_data.get_tile_properties(x, y, 0)

                    if props:
                        min_y = props.get('min_y', y * tile_height)
                        max_y = props.get('max_y', y * tile_height + 100)
                        speed = props.get('speed', 1)

                        platform = MovingPlatform(
                            arcade.Texture(str(id(image)), image),
                            TILE_SCALING,
                            min_y,
                            max_y,
                            speed
                        )
                        platform.center_x = x * tile_width + tile_width // 2
                        platform.center_y = y * tile_height + tile_height // 2
                        self.platform_list.append(platform)

        except Exception as e:
            print(f"Error loading map: {e}")

            platform1 = MovingPlatform(
                arcade.make_soft_square_texture(32, arcade.color.BROWN, 255),
                TILE_SCALING, 32, 256, 2
            )
            platform1.center_x = 200
            platform1.center_y = 100
            self.platform_list.append(platform1)

            platform2 = MovingPlatform(
                arcade.make_soft_square_texture(32, arcade.color.BROWN, 255),
                TILE_SCALING, 232, 384, 1
            )
            platform2.center_x = 400
            platform2.center_y = 300
            self.platform_list.append(platform2)

        self.player_sprite = arcade.Sprite(
            ":resources:images/animated_characters/female_person/femalePerson_idle.png",
            TILE_SCALING
        )
        self.player_sprite.center_x = 100
        self.player_sprite.center_y = 200
        self.player_list.append(self.player_sprite)

        self.physics_engine = arcade.PhysicsEnginePlatformer(
            self.player_sprite,
            self.wall_list,
            GRAVITY
        )

    def on_draw(self):
        self.clear()
        self.ground_list.draw()
        self.wall_list.draw()
        self.platform_list.draw()
        self.player_list.draw()

    def on_update(self, delta_time):
        self.platform_list.update()
        self.physics_engine.update()

        platforms_hit = arcade.check_for_collision_with_list(
            self.player_sprite, self.platform_list
        )

        for platform in platforms_hit:
            if self.player_sprite.change_y <= 0:
                if abs(self.player_sprite.bottom - platform.top) < 10:
                    self.player_sprite.bottom = platform.top
                    self.player_sprite.change_y = 0
                    self.player_sprite.center_y += platform.speed * platform.direction

    def on_key_press(self, key, modifiers):
        if key == arcade.key.LEFT:
            self.player_sprite.change_x = -PLAYER_SPEED
        elif key == arcade.key.RIGHT:
            self.player_sprite.change_x = PLAYER_SPEED
        elif key == arcade.key.UP:
            if self.physics_engine.can_jump():
                self.player_sprite.change_y = LADDER_SPEED
        elif key == arcade.key.R:
            self.setup()
        elif key == arcade.key.ESCAPE:
            arcade.close_window()

    def on_key_release(self, key, modifiers):
        if key == arcade.key.LEFT or key == arcade.key.RIGHT:
            self.player_sprite.change_x = 0
        elif key == arcade.key.UP:
            self.player_sprite.change_y = 0


def setup_game(width=768, height=450, title="Ladders Runner"):
    game = MyGame(width, height, title)
    game.setup()
    return game


def main():
    setup_game(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
    arcade.run()


if __name__ == "__main__":
    main()
