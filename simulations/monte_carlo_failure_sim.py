"""
MESP - Monte Carlo Failure Simulation
Simulates thousands of failure scenarios to test system resilience

This simulation runs randomized failure scenarios including:
- Sensor failures
- Power outages
- Hull breaches
- Fire events
- Resource depletion
- AI malfunctions

Outputs statistical analysis of system survival rates under various conditions.

Author: MESP Development Team
Version: 1.0.0
"""

import random
import numpy as np
from dataclasses import dataclass
from typing import List, Dict, Tuple
from enum import Enum
import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime, timedelta


class FailureType(Enum):
    """Types of failures that can occur"""
    SENSOR_FAULT = "sensor_fault"
    POWER_LOSS = "power_loss"
    HULL_BREACH = "hull_breach"
    FIRE = "fire"
    O2_LEAK = "o2_leak"
    WATER_CONTAMINATION = "water_contamination"
    AI_MALFUNCTION = "ai_malfunction"
    BATTERY_FAILURE = "battery_failure"
    CYBER_ATTACK = "cyber_attack"


@dataclass
class SimulationParams:
    """Parameters for Monte Carlo simulation"""
    num_simulations: int = 10000
    duration_days: int = 30
    num_occupants: int = 4
    initial_battery_percent: float = 100.0
    initial_water_liters: float = 500.0
    initial_food_kg: float = 200.0
    initial_o2_bar: float = 300.0
    
    # Failure probabilities (per day)
    p_sensor_failure: float = 0.01
    p_power_loss: float = 0.005
    p_hull_breach: float = 0.002
    p_fire: float = 0.001
    p_o2_leak: float = 0.003
    p_ai_malfunction: float = 0.01
    p_cyber_attack: float = 0.0001


@dataclass
class SimulationResult:
    """Results from a single simulation run"""
    sim_id: int
    survived: bool
    days_survived: float
    failure_events: List[Dict]
    final_battery: float
    final_water: float
    final_food: float
    final_o2: float
    cause_of_failure: str = "N/A"


class ResourceModel:
    """Models resource consumption and depletion"""
    
    def __init__(self, num_occupants: int):
        self.num_occupants = num_occupants
        
        # Base consumption rates (per person per day)
        self.water_consumption_l_per_day = 3.5
        self.food_consumption_kg_per_day = 0.6  # ~2000 calories
        self.o2_consumption_l_per_day = 550.0
        self.power_consumption_kwh_per_day = 2.5 / num_occupants
        
        # Resource recovery/generation rates
        self.water_recovery_efficiency = 0.93  # 93% from recycling
        self.solar_power_generation_kwh_per_day = 5.0  # If available
        self.o2_generation_from_electrolysis_efficiency = 0.85
    
    def daily_consumption(self, ai_rationing_factor: float = 1.0) -> Dict[str, float]:
        """
        Calculate daily resource consumption
        ai_rationing_factor: 0.5 = half rations, 1.0 = normal, 1.5 = extra
        """
        return {
            'water': self.water_consumption_l_per_day * self.num_occupants * ai_rationing_factor,
            'food': self.food_consumption_kg_per_day * self.num_occupants * ai_rationing_factor,
            'o2': self.o2_consumption_l_per_day * self.num_occupants * ai_rationing_factor,
            'power': self.power_consumption_kwh_per_day * self.num_occupants
        }
    
    def water_recovered_daily(self, water_used: float) -> float:
        """Calculate water recovered from recycling"""
        return water_used * self.water_recovery_efficiency
    
    def power_generated_daily(self, solar_available: bool = True) -> float:
        """Calculate power generated (solar + other sources)"""
        if solar_available:
            return self.solar_power_generation_kwh_per_day
        return 0.0


class MESPSimulator:
    """Monte Carlo simulator for MESP survival scenarios"""
    
    def __init__(self, params: SimulationParams):
        self.params = params
        self.results: List[SimulationResult] = []
        self.resource_model = ResourceModel(params.num_occupants)
    
    def run_single_simulation(self, sim_id: int, verbose: bool = False) -> SimulationResult:
        """Run a single survival scenario simulation"""
        
        # Initialize resources
        battery_kwh = 100.0  # 100 kWh battery
        battery_percent = self.params.initial_battery_percent
        water_liters = self.params.initial_water_liters
        food_kg = self.params.initial_food_kg
        o2_pressure_bar = self.params.initial_o2_bar
        
        # Tracking variables
        failure_events = []
        survived = True
        days_survived = 0.0
        cause_of_failure = "N/A"
        
        # System state
        power_system_online = True
        water_recycling_online = True
        o2_generation_online = True
        ai_system_online = True
        hull_intact = True
        
        # Simulate day by day
        for day in range(self.params.duration_days):
            
            # ===========================
            # CHECK FOR RANDOM FAILURES
            # ===========================
            
            # Sensor failure (doesn't kill you, but degrades control)
            if random.random() < self.params.p_sensor_failure:
                failure_events.append({
                    'day': day,
                    'type': FailureType.SENSOR_FAULT.value,
                    'severity': 'low'
                })
            
            # Power loss (critical)
            if random.random() < self.params.p_power_loss:
                power_system_online = False
                failure_events.append({
                    'day': day,
                    'type': FailureType.POWER_LOSS.value,
                    'severity': 'critical'
                })
                if verbose:
                    print(f"[Day {day}] POWER LOSS EVENT")
            
            # Hull breach (potentially fatal)
            if random.random() < self.params.p_hull_breach:
                hull_intact = False
                failure_events.append({
                    'day': day,
                    'type': FailureType.HULL_BREACH.value,
                    'severity': 'critical'
                })
                # 60% chance of successful evacuation
                if random.random() > 0.6:
                    survived = False
                    cause_of_failure = "Hull breach + failed evacuation"
                    days_survived = day + random.random()
                    break
                else:
                    if verbose:
                        print(f"[Day {day}] Hull breach - successful evacuation")
                    days_survived = day + random.random()
                    break  # Evacuated, end simulation
            
            # Fire (can be suppressed if systems online)
            if random.random() < self.params.p_fire:
                failure_events.append({
                    'day': day,
                    'type': FailureType.FIRE.value,
                    'severity': 'high'
                })
                if power_system_online and random.random() > 0.2:
                    # Fire suppression successful
                    if verbose:
                        print(f"[Day {day}] Fire suppressed successfully")
                else:
                    survived = False
                    cause_of_failure = "Uncontrolled fire"
                    days_survived = day + random.random()
                    break
            
            # O2 leak
            if random.random() < self.params.p_o2_leak:
                o2_pressure_bar *= 0.7  # 30% loss
                failure_events.append({
                    'day': day,
                    'type': FailureType.O2_LEAK.value,
                    'severity': 'medium'
                })
            
            # AI malfunction
            if random.random() < self.params.p_ai_malfunction:
                ai_system_online = False
                failure_events.append({
                    'day': day,
                    'type': FailureType.AI_MALFUNCTION.value,
                    'severity': 'medium'
                })
            
            # Cyber attack (rare but severe)
            if random.random() < self.params.p_cyber_attack:
                failure_events.append({
                    'day': day,
                    'type': FailureType.CYBER_ATTACK.value,
                    'severity': 'high'
                })
                # Air-gapped core protects life support
                # But might lose AI functionality
                ai_system_online = False
            
            # ===========================
            # RESOURCE CONSUMPTION
            # ===========================
            
            # Determine AI rationing factor
            rationing_factor = 1.0
            if ai_system_online:
                # AI can optimize resources
                if water_liters < 100 or food_kg < 30:
                    rationing_factor = 0.75  # AI implements rationing
            else:
                # Without AI, humans might over-consume or panic
                rationing_factor = random.uniform(0.9, 1.2)
            
            # Calculate consumption
            consumption = self.resource_model.daily_consumption(rationing_factor)
            
            water_liters -= consumption['water']
            food_kg -= consumption['food']
            o2_consumed_liters = consumption['o2']
            power_consumed_kwh = consumption['power']
            
            # Water recycling
            if water_recycling_online and power_system_online:
                water_recovered = self.resource_model.water_recovered_daily(consumption['water'])
                water_liters += water_recovered
            
            # O2 generation (from water electrolysis)
            if o2_generation_online and power_system_online and water_liters > 10:
                # Requires power and water
                o2_generated = o2_consumed_liters * self.resource_model.o2_generation_from_electrolysis_efficiency
                # Convert liters to bar (simplified)
                power_consumed_kwh += 0.5  # O2 generation uses power
            else:
                # Rely on stored O2
                o2_pressure_bar -= o2_consumed_liters / 10000  # Simplified conversion
            
            # Power generation and consumption
            power_generated = self.resource_model.power_generated_daily(solar_available=True)
            battery_kwh += power_generated - power_consumed_kwh
            battery_percent = (battery_kwh / 100.0) * 100
            
            # Clamp to limits
            battery_percent = max(0, min(100, battery_percent))
            water_liters = max(0, water_liters)
            food_kg = max(0, food_kg)
            o2_pressure_bar = max(0, o2_pressure_bar)
            
            # ===========================
            # CHECK FOR RESOURCE DEPLETION DEATH
            # ===========================
            
            if o2_pressure_bar < 10 and not o2_generation_online:
                survived = False
                cause_of_failure = "Oxygen depletion"
                days_survived = day + random.random()
                break
            
            if water_liters < 1:
                survived = False
                cause_of_failure = "Water depletion"
                days_survived = day + random.random()
                break
            
            if food_kg < 0.5:
                # Can survive longer without food than water
                if day > 7:  # After 7 days of no food
                    survived = False
                    cause_of_failure = "Starvation"
                    days_survived = day + random.random()
                    break
            
            if battery_percent < 1 and not power_system_online:
                # No power = no life support
                survived = False
                cause_of_failure = "Power failure + battery depletion"
                days_survived = day + random.random()
                break
            
            # ===========================
            # SYSTEM REPAIRS (Crew can fix some things)
            # ===========================
            
            # Chance to repair AI system
            if not ai_system_online and random.random() < 0.3:
                ai_system_online = True
                if verbose:
                    print(f"[Day {day}] AI system repaired")
            
            # Chance to restore power
            if not power_system_online and random.random() < 0.1:
                power_system_online = True
                if verbose:
                    print(f"[Day {day}] Power system restored")
        
        # If we made it through all days
        if survived and days_survived == 0:
            days_survived = self.params.duration_days
        
        return SimulationResult(
            sim_id=sim_id,
            survived=survived,
            days_survived=days_survived,
            failure_events=failure_events,
            final_battery=battery_percent,
            final_water=water_liters,
            final_food=food_kg,
            final_o2=o2_pressure_bar,
            cause_of_failure=cause_of_failure
        )
    
    def run_all_simulations(self, verbose_every: int = 1000):
        """Run all Monte Carlo simulations"""
        print(f"Running {self.params.num_simulations} simulations...")
        print("=" * 60)
        
        for i in range(self.params.num_simulations):
            if i % verbose_every == 0 and i > 0:
                print(f"Completed {i}/{self.params.num_simulations} simulations...")
            
            result = self.run_single_simulation(i, verbose=False)
            self.results.append(result)
        
        print(f"✅ Completed all {self.params.num_simulations} simulations")
    
    def analyze_results(self) -> Dict:
        """Statistical analysis of simulation results"""
        
        total = len(self.results)
        survived_count = sum(1 for r in self.results if r.survived)
        died_count = total - survived_count
        
        survival_rate = survived_count / total * 100
        
        # Days survived statistics
        days_survived = [r.days_survived for r in self.results]
        avg_days = np.mean(days_survived)
        median_days = np.median(days_survived)
        std_days = np.std(days_survived)
        
        # Causes of death
        causes = {}
        for r in self.results:
            if not r.survived:
                cause = r.cause_of_failure
                causes[cause] = causes.get(cause, 0) + 1
        
        # Failure event statistics
        total_failures = sum(len(r.failure_events) for r in self.results)
        avg_failures_per_sim = total_failures / total
        
        failure_type_counts = {}
        for r in self.results:
            for event in r.failure_events:
                ftype = event['type']
                failure_type_counts[ftype] = failure_type_counts.get(ftype, 0) + 1
        
        return {
            'total_simulations': total,
            'survived': survived_count,
            'died': died_count,
            'survival_rate_percent': survival_rate,
            'avg_days_survived': avg_days,
            'median_days_survived': median_days,
            'std_days_survived': std_days,
            'causes_of_death': causes,
            'total_failure_events': total_failures,
            'avg_failures_per_simulation': avg_failures_per_sim,
            'failure_type_counts': failure_type_counts
        }
    
    def generate_report(self):
        """Generate comprehensive analysis report"""
        analysis = self.analyze_results()
        
        print("\n" + "="*80)
        print(" MESP MONTE CARLO SIMULATION - ANALYSIS REPORT")
        print("="*80)
        
        print(f"\n📊 OVERALL STATISTICS")
        print(f"├─ Total Simulations: {analysis['total_simulations']:,}")
        print(f"├─ Survived: {analysis['survived']:,} ({analysis['survival_rate_percent']:.2f}%)")
        print(f"└─ Died: {analysis['died']:,} ({100-analysis['survival_rate_percent']:.2f}%)")
        
        print(f"\n⏱️  SURVIVAL DURATION")
        print(f"├─ Average: {analysis['avg_days_survived']:.2f} days")
        print(f"├─ Median: {analysis['median_days_survived']:.2f} days")
        print(f"└─ Std Dev: {analysis['std_days_survived']:.2f} days")
        
        print(f"\n💀 CAUSES OF DEATH (Top 5)")
        sorted_causes = sorted(analysis['causes_of_death'].items(), key=lambda x: x[1], reverse=True)
        for i, (cause, count) in enumerate(sorted_causes[:5], 1):
            percent = count / analysis['died'] * 100
            print(f"{i}. {cause}: {count} ({percent:.1f}%)")
        
        print(f"\n⚠️  FAILURE EVENTS")
        print(f"├─ Total Failures: {analysis['total_failure_events']:,}")
        print(f"└─ Avg per Simulation: {analysis['avg_failures_per_simulation']:.2f}")
        
        print(f"\n🔧 FAILURE TYPE DISTRIBUTION")
        sorted_failures = sorted(analysis['failure_type_counts'].items(), key=lambda x: x[1], reverse=True)
        for ftype, count in sorted_failures:
            percent = count / analysis['total_failure_events'] * 100
            print(f"├─ {ftype}: {count} ({percent:.1f}%)")
        
        print("\n" + "="*80)
    
    def plot_results(self, save_path: str = "simulation_results.png"):
        """Generate visualization plots"""
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # 1. Survival vs Death Pie Chart
        survived = sum(1 for r in self.results if r.survived)
        died = len(self.results) - survived
        
        axes[0, 0].pie([survived, died], labels=['Survived', 'Died'], 
                       autopct='%1.1f%%', colors=['#4CAF50', '#F44336'])
        axes[0, 0].set_title('Survival Rate')
        
        # 2. Days Survived Distribution
        days = [r.days_survived for r in self.results]
        axes[0, 1].hist(days, bins=30, color='#2196F3', edgecolor='black')
        axes[0, 1].set_xlabel('Days Survived')
        axes[0, 1].set_ylabel('Frequency')
        axes[0, 1].set_title('Distribution of Survival Duration')
        axes[0, 1].axvline(np.mean(days), color='red', linestyle='--', label=f'Mean: {np.mean(days):.1f}')
        axes[0, 1].legend()
        
        # 3. Causes of Death
        causes = {}
        for r in self.results:
            if not r.survived:
                causes[r.cause_of_failure] = causes.get(r.cause_of_failure, 0) + 1
        
        if causes:
            sorted_causes = sorted(causes.items(), key=lambda x: x[1], reverse=True)[:6]
            cause_names = [c[0] for c in sorted_causes]
            cause_counts = [c[1] for c in sorted_causes]
            
            axes[1, 0].barh(cause_names, cause_counts, color='#FF9800')
            axes[1, 0].set_xlabel('Count')
            axes[1, 0].set_title('Top Causes of Death')
        
        # 4. Failure Events Over Time (for first 100 sims)
        failure_timeline = {}
        for r in self.results[:100]:
            for event in r.failure_events:
                day = event['day']
                failure_timeline[day] = failure_timeline.get(day, 0) + 1
        
        if failure_timeline:
            days_list = sorted(failure_timeline.keys())
            counts = [failure_timeline[d] for d in days_list]
            
            axes[1, 1].plot(days_list, counts, marker='o', color='#9C27B0')
            axes[1, 1].set_xlabel('Day')
            axes[1, 1].set_ylabel('Number of Failure Events')
            axes[1, 1].set_title('Failure Events Timeline (First 100 Sims)')
            axes[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"\n📈 Plots saved to: {save_path}")
        plt.close()


def main():
    """Main entry point for Monte Carlo simulation"""
    
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║        MESP - Monte Carlo Failure Simulation                ║
    ║        Testing System Resilience Under Random Failures      ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    # Configure simulation parameters
    params = SimulationParams(
        num_simulations=10000,
        duration_days=30,
        num_occupants=4,
        p_hull_breach=0.002,
        p_fire=0.001,
        p_power_loss=0.005
    )
    
    # Run simulation
    simulator = MESPSimulator(params)
    simulator.run_all_simulations(verbose_every=1000)
    
    # Analyze and report
    simulator.generate_report()
    
    # Generate plots
    simulator.plot_results("mesp_monte_carlo_results.png")
    
    # Export to CSV for further analysis
    df = pd.DataFrame([
        {
            'sim_id': r.sim_id,
            'survived': r.survived,
            'days_survived': r.days_survived,
            'num_failures': len(r.failure_events),
            'cause_of_failure': r.cause_of_failure,
            'final_battery': r.final_battery,
            'final_water': r.final_water,
            'final_food': r.final_food
        }
        for r in simulator.results
    ])
    
    df.to_csv('mesp_simulation_results.csv', index=False)
    print(f"\n💾 Results exported to: mesp_simulation_results.csv")
    
    print("\n✅ Simulation complete!")


if __name__ == "__main__":
    main()
