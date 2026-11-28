import random
import sys

class Item:
    def __init__(self, name):
        self.name = name

class Potion(Item):
    def __init__(self, name, heal_amount, is_mana=False):
        Item.__init__(self, name)
        self.heal_amount = heal_amount
        self.is_mana = is_mana

    def use(self, character):
        if self.is_mana:
            new_mana = character.get_mana() + self.heal_amount
            if new_mana > character.max_mana:
                new_mana = character.max_mana
            character.set_mana(new_mana)
            print(f"{character.name} used {self.name} and restored {self.heal_amount} Mana!")
        else:
            new_hp = character.get_hp() + self.heal_amount
            if new_hp > character.max_hp:
                new_hp = character.max_hp
            character.set_hp(new_hp)
            print(f"{character.name} used {self.name} and restored {self.heal_amount} HP!")

class Equipment(Item):
    def __init__(self, name, stat_boost, slot):
        Item.__init__(self, name)
        self.stat_boost = stat_boost  
        self.slot = slot

class Character:
    def __init__(self, name, hp, attack, defense, mana):
        self.name = name
        self.max_hp = hp
        self._hp = hp
        
        if attack < 1:
            self.base_attack = 1
        else:
            self.base_attack = attack
            
        if defense < 0:
            self.base_defense = 0
        else:
            self.base_defense = defense
            
        self.max_mana = mana
        self._mana = mana
        self.is_defending = False
        self.weapon = None
        self.armor = None

    def get_hp(self):
        return self._hp

    def set_hp(self, value):
        if value < 0:
            self._hp = 0
        elif value > self.max_hp:
            self._hp = self.max_hp
        else:
            self._hp = value

    def get_mana(self):
        return self._mana

    def set_mana(self, value):
        if value < 0:
            self._mana = 0
        elif value > self.max_mana:
            self._mana = self.max_mana
        else:
            self._mana = value

    def get_attack(self):
        boost = self.weapon.stat_boost if self.weapon else 0
        val = self.base_attack + boost
        if val < 1:
            return 1
        return val

    def get_defense(self):
        boost = self.armor.stat_boost if self.armor else 0
        defending_bonus = 5 if self.is_defending else 0
        val = self.base_defense + boost + defending_bonus
        if val < 0:
            return 0
        return val

    def is_alive(self):
        return self.get_hp() > 0

    def take_damage(self, amount):
        actual_damage = amount - self.get_defense()
        if actual_damage < 1:
            actual_damage = 1
        new_hp = self.get_hp() - actual_damage
        self.set_hp(new_hp)
        print(f"{self.name} takes {actual_damage} damage! (HP: {self.get_hp()}/{self.max_hp})")

    def display_stats(self):
        print(f"\n--- {self.name}'s Status ---")
        print(f"HP: {self.get_hp()}/{self.max_hp} | Mana: {self.get_mana()}/{self.max_mana}")
        print(f"Attack: {self.get_attack()} (Base: {self.base_attack})")
        print(f"Defense: {self.get_defense()} (Base: {self.base_defense})")
        w_name = self.weapon.name if self.weapon else "None"
        a_name = self.armor.name if self.armor else "None"
        print(f"Equipped Weapon: {w_name} | Equipped Armor: {a_name}")

class Hero(Character):
    def __init__(self, name, class_name, hp, attack, defense, mana):
        Character.__init__(self, name, hp, attack, defense, mana)
        self.class_name = class_name
        self.level = 1
        self.exp = 0
        self.exp_to_level = 100
        self.inventory = [
            Potion("Health Potion", 50),
            Potion("Mana Potion", 30, is_mana=True)
        ]

    def gain_exp(self, amount):
        self.exp += amount
        print(f"{self.name} gained {amount} EXP! ({self.exp}/{self.exp_to_level})")
        if self.exp >= self.exp_to_level:
            self.level_up()

    def level_up(self):
        self.level += 1
        self.exp -= self.exp_to_level
        self.exp_to_level = int(self.exp_to_level * 1.5)
        self.max_hp += 25
        self.set_hp(self.max_hp)
        self.base_attack += 5
        self.base_defense += 3
        self.max_mana += 15
        self.set_mana(self.max_mana)
        print(f"\nLEVEL UP! {self.name} reached Level {self.level}! All stats increased!\n")

    def special_ability(self, target):
        raise NotImplementedError("Subclasses must implement special ability.")

class Warrior(Hero):
    def __init__(self, name):
        Hero.__init__(self, name, "Warrior", 130, 16, 8, 30)

    def special_ability(self, target):
        cost = 10
        if self.get_mana() < cost:
            print("Not enough Mana for Heavy Slash!")
            return False
        self.set_mana(self.get_mana() - cost)
        print(f"{self.name} uses Heavy Slash on {target.name}!")
        target.take_damage(int(self.get_attack() * 1.8))
        return True

class Mage(Hero):
    def __init__(self, name):
        Hero.__init__(self, name, "Mage", 85, 10, 4, 70)

    def special_ability(self, target):
        cost = 25
        if self.get_mana() < cost:
            print("Not enough Mana for Fireball!")
            return False
        self.set_mana(self.get_mana() - cost)
        print(f"{self.name} casts Fireball on {target.name}!")
        target.take_damage(45)
        return True

class Archer(Hero):
    def __init__(self, name):
        Hero.__init__(self, name, "Archer", 100, 14, 6, 40)

    def special_ability(self, target):
        cost = 15
        if self.get_mana() < cost:
            print("Not enough Mana for Rapid Shot!")
            return False
        self.set_mana(self.get_mana() - cost)
        print(f"{self.name} unleashes Rapid Shot on {target.name}!")
        target.take_damage(int(self.get_attack() * 1.2))
        target.take_damage(int(self.get_attack() * 1.2))
        return True

class Enemy(Character):
    def __init__(self, name, hp, attack, defense, mana, exp_reward):
        Character.__init__(self, name, hp, attack, defense, mana)
        self.exp_reward = exp_reward

    def ai_turn(self, hero):
        if self.is_alive():
            print(f"\n--- {self.name}'s Turn ---")
            self.is_defending = False
            hero.take_damage(self.get_attack())

class Goblin(Enemy):
    def __init__(self):
        Enemy.__init__(self, "Goblin", 50, 12, 3, 0, 50)

class Orc(Enemy):
    def __init__(self):
        Enemy.__init__(self, "Orc", 95, 18, 6, 0, 90)

class DragonBoss(Enemy):
    def __init__(self):
        Enemy.__init__(self, "Dragon Boss", 220, 24, 10, 50, 250)

    def ai_turn(self, hero):
        if self.is_alive():
            print(f"\n--- {self.name}'s Turn ---")
            self.is_defending = False
            if random.random() < 0.4 and self.get_mana() >= 20:
                self.set_mana(self.get_mana() - 20)
                print(f"{self.name} breathes a devastating Flame Wave!")
                hero.take_damage(45)
            else:
                hero.take_damage(self.get_attack())

class Game:
    def __init__(self):
        self.hero = None

    def get_valid_input(self, prompt, low, high):
        while True:
            val = input(prompt).strip()
            if val.isdigit():
                num = int(val)
                if low <= num <= high:
                    return num
            print(f"Invalid input! Please enter a number between {low} and {high}.")

    def setup_hero(self):
        print("=========================================")
        print("   TURN-BASED RPG BATTLE SIMULATOR       ")
        print("=========================================")
        
        name = input("Enter your hero's name: ").strip()
        if not name:
            name = "Hero"

        print("\nChoose your Character Class:")
        print("1. Warrior (High HP & Attack, Medium Defense)")
        print("2. Mage (High Mana & Powerful Spells, Low HP)")
        print("3. Archer (Balanced Stats, Multi-hit Ability)")

        choice = self.get_valid_input("Select class (1-3): ", 1, 3)
        if choice == 1:
            self.hero = Warrior(name)
        elif choice == 2:
            self.hero = Mage(name)
        elif choice == 3:
            self.hero = Archer(name)

        print(f"\n{self.hero.name} the {self.hero.class_name} steps into adventure!")
        self.hero.display_stats()

    def battle(self, enemy):
        print(f"\nBATTLE START: {self.hero.name} vs {enemy.name}")

        while self.hero.is_alive() and enemy.is_alive():
            self.hero.display_stats()
            print(f"Enemy: {enemy.name} | Enemy HP: {enemy.get_hp()}/{enemy.max_hp}")
            
            print("\nChoose Action:")
            print("1. Basic Attack")
            print("2. Special Ability")
            print("3. Use Item (Potion)")
            print("4. Equip Gear")
            print("5. Defend")

            action = self.get_valid_input("Enter choice (1-5): ", 1, 5)
            self.hero.is_defending = False

            if action == 1:
                print(f"\n{self.hero.name} attacks {enemy.name}!")
                enemy.take_damage(self.hero.get_attack())
            elif action == 2:
                success = self.hero.special_ability(enemy)
                if not success:
                    continue  
            elif action == 3:
                if not self.hero.inventory:
                    print("Your inventory is empty!")
                    continue
                print("\nInventory:")
                
                idx_counter = 0
                while idx_counter < len(self.hero.inventory):
                    item = self.hero.inventory[idx_counter]
                    print(f"{idx_counter + 1}. {item.name}")
                    idx_counter += 1

                item_idx = self.get_valid_input("Select item number to use (or 0 to cancel): ", 0, len(self.hero.inventory))
                if item_idx == 0:
                    continue
                
                idx = item_idx - 1
                item = self.hero.inventory.pop(idx)
                item.use(self.hero)
            elif action == 4:
                print("\nAvailable Equipment:")
                print("1. Iron Sword (Weapon: Attack +10)")
                print("2. Steel Armor (Armor: Defense +6)")
                gear_choice = self.get_valid_input("Choose equipment to equip (1-2, or 0 to cancel): ", 0, 2)
                if gear_choice == 1:
                    self.hero.weapon = Equipment("Iron Sword", 10, "weapon")
                    print("Equipped Iron Sword!")
                elif gear_choice == 2:
                    self.hero.armor = Equipment("Steel Armor", 6, "armor")
                    print("Equipped Steel Armor!")
                else:
                    continue
            elif action == 5:
                self.hero.is_defending = True
                print(f"{self.hero.name} takes a defensive stance, boosting defense for this turn.")

            if not enemy.is_alive():
                print(f"\nVictory! {enemy.name} was defeated!")
                self.hero.gain_exp(enemy.exp_reward)
                if random.random() < 0.6:
                    loot = Potion("Health Potion", 50)
                    self.hero.inventory.append(loot)
                    print(f"Loot dropped: Found a {loot.name}!")
                break

            enemy.ai_turn(self.hero)

            if not self.hero.is_alive():
                print(f"\nGAME OVER: {self.hero.name} was slain by {enemy.name}...")
                break

    def play(self):
        self.setup_hero()
        encounters = [Goblin(), Orc(), DragonBoss()]

        for i in range(len(encounters)):
            enemy = encounters[i]
            print(f"\n=========================================")
            print(f"   ENCOUNTER {i + 1} OF {len(encounters)}: A wild {enemy.name} appears!")
            print(f"=========================================")
            self.battle(enemy)
            
            if not self.hero.is_alive():
                break
            
            print("\nResting between battles...")
            self.hero.set_hp(self.hero.max_hp)
            self.hero.set_mana(self.hero.max_mana)

        if self.hero.is_alive():
            print(f"\n=========================================")
            print(f"CONGRATULATIONS! {self.hero.name} defeated the Dragon Boss and saved the realm!")
            print(f"=========================================")

if __name__ == "__main__":
    game = Game()
    game.play()
