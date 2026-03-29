##!python3.13.3
import config as config
from flask import Flask, render_template, request, redirect, url_for, session, flash # Added flash
from random import randint
from textwrap import dedent
import datetime
def connect_to_db():
    # Access config variables directly
    db_url = config.DATABASE_URL
    #print(f"Connecting to database: {db_url}")
    # ... actual database connection logic ...

def call_api():
    api_key = config.API_KEY
    if not api_key:
        #print("WARNING: APPTEST_API_KEY not set. API calls will be skipped")
        return
    timeout = config.API_TIMEOUT
    #print(f"Using API Key starting with: {api_key[:5]}...")
    #print(f"API Timeout: {timeout} seconds")
    # ... actual API call logic ...

def run_app():
    #print(f"Starting application: {config.APP_NAME}")
    #print(f"Debug mode: {'ON' if config.DEBUG else 'OFF'}")
    connect_to_db()
    call_api()
app = Flask(__name__)
# IMPORTANT: Keep a strong, secret key for session security!
app.secret_key = config.SECRET_KEY 

# --- Constants for Scene Names/Signals ---
CENTRAL_CORRIDOR = 'central_corridor'
LASER_WEAPON_ARMORY = 'laser_weapon_armory'
THE_BRIDGE = 'the_bridge'
ESCAPE_POD = 'escape_pod'
DEATH = 'death'
FINISHED = 'finished'
CLOSE_WINDOW = 'close_window_signal'
VICTORY = 'victory'
@app.context_processor
def inject_global_vars():
    return dict(
        config=config,  # Makes your config.py variables available as 'config.VARIABLE_NAME'
        now=datetime.datetime.now(datetime.timezone.utc), # For {{ now.year }}
        DEATH=DEATH,
        VICTORY=VICTORY,
        FINISHED=FINISHED
        # Add any other global constants you want accessible in all templates
    )
# --- Game Scene Classes (Mostly Stateless) ---
class Scene(object):
    """Base class for all scenes in the game."""
    def __init__(self, description, options):
        self.description = description
        self.options = options

    def play(self, action):
        """Processes action using session state, returns next scene name/signal."""
        raise NotImplementedError("Subclasses must implement play.")

class Death(Scene):
    quips = [
        "You kinda suck at this.",
        "Your Mom would be proud...if she were smarter.",
        "Such a luser.",
        "I have a small puppy that's better at this.",
        "You're worse than your Dad's jokes."
    ]
    def __init__(self):
        quip = self.quips[randint(0, len(self.quips) - 1)]
        description = dedent(f"""
            You died. {quip}
        """)
        options = [""]
        super().__init__(description, options)

    def play(self, action):
        if action and action.upper() == "Y":
            return CENTRAL_CORRIDOR
        elif action and action.upper() == "N":
            return CLOSE_WINDOW
        else:
            flash("Invalid choice. Please enter Y or N.")
            return DEATH # Stay in Death scene

class CentralCorridor(Scene):
    def __init__(self):
        description = dedent("""
            The Gothons of Planet Percal #25 have invaded your ship and
            destroyed your entire crew. You are the last surviving
            member and your last mission is to get the neutron destruct
            bomb from the Weapons Armory, put it in the bridge, and
            blow the ship up after getting into an escape pod.

            You're running down the central corridor to the Weapons
            Armory when a Gothon jumps out, red scaly skin, dark grimy
            teeth, and evil clown costume flowing around his hate
            filled body. He's blocking the door to the Armory and he's
            about to pull a weapon to blast you.
            """)
        options = ["Shoot!", "Dodge!", "Tell a joke"]
        super().__init__(description, options)

    def play(self, action):
        if action == "Shoot!":
            flash("Quick on the draw you yank out your blaster and fire it at the Gothon.")
            flash("The Gothon's surprisingly agile, sidestepping your shot with a sneer.")
            flash("Before you can react, its own weapon is up, and a searing pain is the last thing you feel.")
            return DEATH
        elif action == "Dodge!":
            flash("Like a world-class boxer, you attempt to dodge, weave, and slip past the Gothon.")
            flash("But this Gothon has seen your moves before (on a training holovid, probably).")
            flash("It anticipates your feint and a heavy blow sends you sprawling, vision fading to black.")
            return DEATH
        elif action == "Tell a joke":
            # State needs to be initialized for the *next* scene here
            # Initialize armory state when transitioning *to* it
            if config.DEBUG:
                code = "111"
                flash("DEBUG MODE")
            else:
                code = f"{randint(1,3)}{randint(1,3)}{randint(1,3)}"
            flash("You clear your throat. The Gothon pauses, weapon half-raised, curiosity flickering in its beady eyes.")
            flash("Your joke, surprisingly, lands! The Gothon lets out a series of guttural chortles, its guard momentarily down.")
            flash("Seizing the moment, you dash past the bewildered alien towards the Laser Weapon Armory door.")
            session['armory_state'] = {
                'code': code,
                'guesses': 0
            }
            #print(f"DEBUG: Code is {session['armory_state']['code']}") # For testing
            return LASER_WEAPON_ARMORY
        else:
            flash(f"'{action}' doesn't seem to work here.")
            return CENTRAL_CORRIDOR

class LaserWeaponArmory(Scene):
    def __init__(self):
        description = dedent("""
            You do a dive roll into the Weapon Armory, crouch and scan
            the room for more Gothons that might be hiding. It's dead
            quiet, too quiet. You stand up and run to the far side of
            the room and find the neutron bomb in its container.
            There's a keypad lock on the box. You need the code to
            get the bomb out. Get the code wrong 10 times and
            the lock closes forever and you can't get the bomb.
            The code is 3 digits. You know that Gothons are slow and 
            stupid creatures that can only remember 1, 2, or 3 for their codes.
            """)
        options = ["Enter 3-digit code"] # Placeholder text
        super().__init__(description, options)
        # NO state stored here

    def play(self, action):
        # Retrieve state from session. Should have been set by CentralCorridor.
        armory_state = session.get('armory_state')
        if not armory_state:
            # Should not happen if game flow is correct, but handle defensively
            flash("Error: Armory state missing. Resetting.")
            return DEATH # Or maybe CENTRAL_CORRIDOR

        code = armory_state['code']
        guesses = armory_state['guesses']

        if action == code:
            
            flash(f"The code '{action}' clicks! Green light. The heavy container hisses open, revealing the neutron bomb.")
            flash("Its ominous hum fills the small room. Time to move!")
            session.pop('armory_state', None) # Clean up state
            return THE_BRIDGE
        else:
            guesses += 1
            armory_state['guesses'] = guesses # Update guesses in the dictionary
            flash(f"Code '{action}'... BZZZZED! Red light. Incorrect.")
            if guesses >= 10:
                flash("The keypad emits a final, mournful BEEP, then goes dark.")
                flash("A wisp of smoke curls from the mechanism. It's fused shut. You've failed.")
                flash(f"(Psst, the code was {code}. Not that it helps you now.)")
                flash("Everything goes black.")
                session.pop('armory_state', None) # Clean up state
                return DEATH
            else:
                remaining = 10 - guesses
                flash(f"You have {remaining} guess(es) left. Try Again.")
                session['armory_state'] = armory_state # Store updated state back
                return LASER_WEAPON_ARMORY # Stay in this scene

class TheBridge(Scene):
    def __init__(self):
        description = dedent("""
            You burst onto the Bridge with the neutron destruct bomb clutched tightly in your hands. 
            Five hulking Gothons, each with an even more grotesque clown costume than the last, 
            are startled by your sudden appearance. They haven't drawn their weapons yet, 
            clearly wary of the active bomb you're holding. The air crackles with tension.
            """)
        options = ["Throw the Bomb", "Slowly place the Bomb"]
        super().__init__(description, options)

    def play(self, action):
        if action == "Throw the Bomb":
            flash("In a surge of adrenaline-fueled panic, you hurl the bomb towards the Gothons.")
            flash("It's a clumsy throw. The bomb bounces off a Gothon's helmet and skitters under a console.")
            flash("The Gothons, initially surprised, now look very, very angry. This won't end well for you.")
            return DEATH
        elif action == "Slowly place the Bomb":
             # Initialize escape pod state when transitioning *to* it
            flash("With nerves of steel, you carefully walk to the main console and gently place the bomb.")
            flash("You arm it, the timer blinking a menacing red: 60 seconds. Time to find that escape pod!")
            session['good_pod'] = randint(1, 3)
            #print(f"DEBUG: Good pod is {session['good_pod']}") # For testing
            return ESCAPE_POD
        else:
            flash(f"'{action}' doesn't seem to work here.")
            return THE_BRIDGE

class EscapePod(Scene):
    def __init__(self):
        description = dedent("""
            You rush through the ship desperately trying to make it
            the escape pod before the whole ship explodes. It seems
            like hardly any Gothons are on the ship, so your run is
            clear of interference. You get to the chamber with the
            escape pods, and now need to pick one to take. Some of
            them could be damaged but you don't have time to look.
            There's 3 pods, which one do you take? (Enter 1-5)
            """)
        options = ["Enter pod number (1-3)"] # Placeholder text
        super().__init__(description, options)
        # NO state stored here

    def play(self, action):
        # Retrieve state from session. Should have been set by TheBridge.
        good_pod = session.get('good_pod')

        if good_pod is None: # Check specifically for None, as 0 could be valid if range changed
            flash("Error: Escape pod state missing. Resetting.")
            return DEATH # Or maybe CENTRAL_CORRIDOR

        try:
            guess = int(action)
            if guess == good_pod:
                flash(f"You dive into pod #{guess} and slam the eject button with all your might.")
                flash("With a jolt, the pod shoots out into the blackness of space, moments before...")
                flash("A blinding flash behind you signifies the Gothon ship's magnificent, and timely, demise.")
                session.pop('good_pod', None) # Clean up state
                return VICTORY
            else:
                flash(f"You leap into pod #{guess} and hit eject. The pod launches... for about three seconds.")
                flash("Then, a horrible screeching sound, warning lights, and the cold vacuum of space rushes in.")
                flash("Turns out, this one *was* damaged. Bad luck.")

                session.pop('good_pod', None) # Clean up state
                return DEATH
        except (ValueError, TypeError):
            flash(f"'{action}' is not a valid pod number. Enter a number between 1 and 3.")
            return ESCAPE_POD # Stay in this scene

class Finished(Scene):
    def __init__(self):
        description = dedent("""
            You jump into the correct pod... You won!
            """)
        super().__init__(description, []) # No options

    def play(self, action):
        # Game is over, no actions possible
        return FINISHED

class Victory(Scene):
    def __init__(self):
        description = dedent("""
            You've successfully escaped the Gothon ship!
            The neutron bomb detonated, obliterating the Gothon threat.
            You are a true hero of the cosmos!

            The galaxy will sing songs of your bravery.""")
        options = ['Play Again', 'Quit']
        super().__init__(description, options)
    def play(self, action):
        if action == 'Play Again':
            return CENTRAL_CORRIDOR
        elif action == 'Quit':
            return CLOSE_WINDOW
        else:
            return VICTORY

# --- Game Map (Stores Scene Classes) ---
class Map(object):
    def __init__(self, start_scene_name):
        self.start_scene_name = start_scene_name

    """Manages scene transitions using scene classes."""
    scenes = {
        CENTRAL_CORRIDOR: CentralCorridor, # Store the Class
        LASER_WEAPON_ARMORY: LaserWeaponArmory,
        THE_BRIDGE: TheBridge,
        ESCAPE_POD: EscapePod,
        DEATH: Death,
        FINISHED: Finished,
        VICTORY: Victory
    }
    start_scene_name = CENTRAL_CORRIDOR # Define start scene name here

    def next_scene(self, scene_name):
        """Gets a NEW INSTANCE of the scene object for the given name."""
        scene_class = self.scenes.get(scene_name)
        if not scene_class:
            return self.scenes.get(DEATH)() # Return instance of Death
        return scene_class() # Create instance

    def opening_scene(self):
        """Gets an instance of the starting scene object."""
        return self.next_scene(self.start_scene_name)

# --- Flask Routes ---
@app.route('/victory')
def victory():
    vsi = Victory()
    return render_template('victory.html', scene=vsi)

@app.route('/')
@app.route('/index')
@app.route('/hello')
def index():
    """Serves the launcher page and clears old session state."""
    # Clear all game-related session data
    for key in ['current_scene_name', 'armory_state', 'good_pod']:
        session.pop(key, None)
    return render_template("launcher.html")

@app.route("/game", methods=['GET', 'POST'])
def game():
    """Main route to handle game logic and display scenes."""
    game_map = Map(CENTRAL_CORRIDOR) # Map provides scene blueprints

    current_scene_name = session.get('current_scene_name')

    # Reset game if needed (e.g., first visit, or after game over)
    if not current_scene_name:
        current_scene_name = game_map.start_scene_name
        session['current_scene_name'] = current_scene_name
        # Clear specific state just in case it lingered somehow
        session.pop('armory_state', None)
        session.pop('good_pod', None)
# Get a fresh instance of the scene class for this request
    current_scene_instance = game_map.next_scene(current_scene_name)
    if request.method == 'POST':
        action = request.form.get('action')
        if not action:
            flash("Please enter an action.")
            return redirect(url_for('game'))

        # Let the scene instance process the action using session state
        next_scene_name_or_signal = current_scene_instance.play(action)

        # Handle signals first
        if next_scene_name_or_signal == CLOSE_WINDOW:
            # Clear session before closing attempt
            session.pop('current_scene_name', None)
            session.pop('armory_state', None)
            session.pop('good_pod', None)
            return render_template("close.html")

        # Update session with the next scene name if it's valid
        if next_scene_name_or_signal in game_map.scenes:
             session['current_scene_name'] = next_scene_name_or_signal
        else:
             # Should be handled within play() methods, but as a fallback:
             #print(f"ERROR: play() returned invalid name/signal: {next_scene_name_or_signal}")
             flash("An unexpected error occurred. Returning to start.")
             session['current_scene_name'] = game_map.start_scene_name # Go back to start on error

        return redirect(url_for('game')) # Redirect after POST

    else: # GET request
        # Pass the scene instance to the template
        if current_scene_name == VICTORY:
            return render_template('victory.html', scene=current_scene_instance)
        else:
            return render_template('game.html', scene=current_scene_instance) # Pass the whole instance

if __name__ == '__main__':
    run_app() #call initialization/setup
    app.run(host='0.0.0.0', port=5000, debug=config.DEBUG)
print