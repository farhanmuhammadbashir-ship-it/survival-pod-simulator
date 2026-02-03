"""
MESP - Multi-Environment Survival Pod System
Main Control Loop

This is the central control system that orchestrates all pod operations:
- Sensor data acquisition and validation
- AI decision making across 5 specialized agents
- Digital logic safety filtering
- Actuator command execution
- Multi-user resource management

Author: MESP Development Team
License: MIT
Version: 1.0.0
"""

import time
import logging
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum, auto
import json
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('mesp_system.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# ============================================
# ENUMERATIONS & CONSTANTS
# ============================================

class FSMState(Enum):
    """Finite State Machine States"""
    NORMAL = auto()
    ALERT = auto()
    EMERGENCY = auto()
    SURVIVAL_LOCKDOWN = auto()
    EVACUATION = auto()


class Priority(Enum):
    """AI Agent Priority Levels"""
    EMERGENCY = 1  # Highest
    HEALTH = 2
    ENVIRONMENT = 3
    RESOURCE = 4
    PSYCHOLOGY = 5  # Lowest


# System constants
MAIN_LOOP_FREQUENCY_HZ = 10  # 10Hz = 100ms cycle time
AI_HEARTBEAT_TIMEOUT = 5  # Number of missed cycles before AI failure
SENSOR_TIMEOUT_CYCLES = 3  # Cycles before sensor marked as failed


# ============================================
# DATA STRUCTURES
# ============================================

@dataclass
class SensorReading:
    """Individual sensor reading with metadata"""
    sensor_id: str
    value: float
    timestamp: datetime
    valid: bool = True
    quality: float = 1.0  # 0.0 to 1.0


@dataclass
class SensorData:
    """Collection of all sensor readings"""
    # Environmental
    internal_temp: float = 22.0  # Celsius
    external_temp: float = 0.0
    internal_pressure: float = 101.3  # kPa
    external_pressure: float = 101.3
    o2_percentage: float = 21.0
    co2_ppm: float = 400.0
    
    # Structural
    hull_stress: float = 0.0  # Percentage of yield strength
    vibration_level: float = 0.0  # G-force
    water_intrusion: bool = False
    
    # Power & Resources
    battery_voltage: float = 400.0  # Volts
    battery_percentage: float = 100.0
    battery_temp: float = 25.0
    power_draw: float = 2.5  # kW
    
    # Resources
    water_level_percent: float = 100.0
    food_weight_kg: float = 200.0
    o2_tank_pressure_bar: float = 300.0
    
    # Safety flags
    fire_detected: bool = False
    hull_breach: bool = False
    
    # Metadata
    failed_sensors: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class UserProfile:
    """Individual user profile and health data"""
    user_id: str
    name: str
    age: int
    weight_kg: float
    height_cm: float
    
    # Real-time vitals
    heart_rate: int = 70
    spo2: int = 98
    body_temp: float = 37.0
    activity_level: str = "MODERATE"  # LOW, MODERATE, HIGH
    stress_score: float = 0.3  # 0.0 to 1.0
    
    # Resource allocation
    daily_calories: float = 2000.0
    daily_water_liters: float = 3.5
    daily_oxygen_liters: float = 550.0
    
    # Status
    health_status: str = "HEALTHY"  # HEALTHY, MONITORED, AT_RISK, CRITICAL


@dataclass
class AIRecommendation:
    """Recommendation from a single AI agent"""
    ai_name: str
    priority: Priority
    action: str
    parameters: Dict = field(default_factory=dict)
    confidence: float = 0.0  # 0.0 to 1.0
    reasoning: str = ""


@dataclass
class Command:
    """Actuator command"""
    target: str
    action: str
    value: Optional[float] = None
    priority: str = "NORMAL"  # NORMAL, HIGH, IMMEDIATE


# ============================================
# SENSOR MANAGEMENT
# ============================================

class SensorManager:
    """Manages all sensor readings and validation"""
    
    def __init__(self):
        self.previous_readings: Dict[str, float] = {}
        self.sensor_fault_counts: Dict[str, int] = {}
        logger.info("SensorManager initialized")
    
    def acquire_all_sensors(self) -> SensorData:
        """
        Acquire readings from all sensors
        In production, this would interface with actual hardware
        """
        # Simulated sensor readings - replace with actual hardware interface
        data = SensorData()
        
        # In real system, read from hardware here
        # data.internal_temp = read_i2c_sensor(TEMP_SENSOR_ADDR)
        # etc.
        
        logger.debug(f"Acquired sensor data: Temp={data.internal_temp}°C, O2={data.o2_percentage}%")
        return data
    
    def validate_and_filter(self, raw_data: SensorData) -> SensorData:
        """
        Validate sensor data and apply filtering
        Returns validated data with failed sensors marked
        """
        validated = raw_data
        
        # Temperature validation
        if not (-273 < validated.internal_temp < 100):
            logger.warning(f"Invalid temperature reading: {validated.internal_temp}")
            validated.failed_sensors.append("internal_temp")
            validated.internal_temp = self.previous_readings.get("internal_temp", 22.0)
        
        # Gradient check - temperature can't change > 10°C per cycle (100ms)
        if "internal_temp" in self.previous_readings:
            temp_delta = abs(validated.internal_temp - self.previous_readings["internal_temp"])
            if temp_delta > 10:
                logger.error(f"Impossible temperature gradient: {temp_delta}°C in 100ms")
                validated.failed_sensors.append("internal_temp_gradient")
        
        # Oxygen percentage validation
        if not (0 <= validated.o2_percentage <= 100):
            logger.warning(f"Invalid O2 reading: {validated.o2_percentage}")
            validated.failed_sensors.append("o2_percentage")
            validated.o2_percentage = self.previous_readings.get("o2_percentage", 21.0)
        
        # Pressure validation
        if validated.internal_pressure < 50 or validated.internal_pressure > 150:
            logger.warning(f"Abnormal pressure: {validated.internal_pressure} kPa")
            # Don't mark as failed, but log for AI attention
        
        # Update previous readings for next cycle
        self.previous_readings["internal_temp"] = validated.internal_temp
        self.previous_readings["o2_percentage"] = validated.o2_percentage
        
        return validated
    
    def apply_triple_modular_redundancy(self, sensor_id: str, values: List[float]) -> float:
        """
        For critical sensors with 3 redundant units, return median value
        """
        if len(values) != 3:
            logger.error(f"TMR requires exactly 3 values, got {len(values)}")
            return values[0]
        
        sorted_values = sorted(values)
        median = sorted_values[1]
        
        # Check if any value deviates more than 5% from median
        for val in values:
            if abs(val - median) / median > 0.05:
                logger.warning(f"TMR deviation detected for {sensor_id}: {values}")
        
        return median


# ============================================
# AI DECISION ENGINE
# ============================================

class AIAgent:
    """Base class for AI agents"""
    
    def __init__(self, name: str, priority: Priority):
        self.name = name
        self.priority = priority
        logger.info(f"AI Agent '{name}' initialized with priority {priority.name}")
    
    def process(self, sensor_data: SensorData, users: List[UserProfile]) -> AIRecommendation:
        """Process sensor data and return recommendation - Override in subclasses"""
        raise NotImplementedError


class EnvironmentRiskAI(AIAgent):
    """Predicts environmental threats and structural integrity"""
    
    def __init__(self):
        super().__init__("Environment Risk AI", Priority.ENVIRONMENT)
    
    def process(self, sensor_data: SensorData, users: List[UserProfile]) -> AIRecommendation:
        # Check hull stress
        if sensor_data.hull_stress > 80:
            return AIRecommendation(
                ai_name=self.name,
                priority=self.priority,
                action="ALERT_STRUCTURAL_CRITICAL",
                confidence=0.95,
                reasoning=f"Hull stress at {sensor_data.hull_stress}% of yield strength"
            )
        
        # Check external environment
        if abs(sensor_data.external_temp) > 200:
            return AIRecommendation(
                ai_name=self.name,
                priority=self.priority,
                action="INCREASE_INSULATION",
                confidence=0.85,
                reasoning=f"Extreme external temperature: {sensor_data.external_temp}°C"
            )
        
        return AIRecommendation(
            ai_name=self.name,
            priority=self.priority,
            action="MONITOR_NORMAL",
            confidence=0.9,
            reasoning="All environmental parameters within normal range"
        )


class ResourceManagementAI(AIAgent):
    """Optimizes resource allocation and rationing"""
    
    def __init__(self):
        super().__init__("Resource Management AI", Priority.RESOURCE)
    
    def process(self, sensor_data: SensorData, users: List[UserProfile]) -> AIRecommendation:
        # Check battery level
        if sensor_data.battery_percentage < 20:
            return AIRecommendation(
                ai_name=self.name,
                priority=self.priority,
                action="REDUCE_POWER_CONSUMPTION",
                parameters={"target_reduction_percent": 30},
                confidence=0.92,
                reasoning=f"Battery at {sensor_data.battery_percentage}% - conservation required"
            )
        
        # Check water reserves
        days_water_remaining = (sensor_data.water_level_percent / 100) * 500 / (len(users) * 3.5)
        if days_water_remaining < 7:
            return AIRecommendation(
                ai_name=self.name,
                priority=self.priority,
                action="RATION_WATER",
                parameters={"daily_liters_per_person": 2.5},
                confidence=0.88,
                reasoning=f"Only {days_water_remaining:.1f} days of water remaining"
            )
        
        return AIRecommendation(
            ai_name=self.name,
            priority=self.priority,
            action="NORMAL_OPERATIONS",
            confidence=0.85,
            reasoning="Resource levels adequate"
        )


class HealthFatigueAI(AIAgent):
    """Monitors user health and fatigue"""
    
    def __init__(self):
        super().__init__("Health & Fatigue AI", Priority.HEALTH)
    
    def process(self, sensor_data: SensorData, users: List[UserProfile]) -> AIRecommendation:
        # Check for hypoxia risk
        if sensor_data.o2_percentage < 19:
            return AIRecommendation(
                ai_name=self.name,
                priority=self.priority,
                action="INJECT_EMERGENCY_O2",
                confidence=0.98,
                reasoning=f"O2 level at {sensor_data.o2_percentage}% - hypoxia risk"
            )
        
        # Check user vitals
        for user in users:
            if user.spo2 < 90:
                return AIRecommendation(
                    ai_name=self.name,
                    priority=self.priority,
                    action="MEDICAL_ALERT",
                    parameters={"user_id": user.user_id, "condition": "LOW_SPO2"},
                    confidence=0.95,
                    reasoning=f"User {user.name} SpO2 at {user.spo2}%"
                )
        
        return AIRecommendation(
            ai_name=self.name,
            priority=self.priority,
            action="HEALTH_NORMAL",
            confidence=0.9,
            reasoning="All users within healthy parameters"
        )


class PsychologyAI(AIAgent):
    """Manages psychological wellbeing and conflict"""
    
    def __init__(self):
        super().__init__("Psychology AI", Priority.PSYCHOLOGY)
    
    def process(self, sensor_data: SensorData, users: List[UserProfile]) -> AIRecommendation:
        # Check average stress levels
        avg_stress = sum(u.stress_score for u in users) / len(users)
        
        if avg_stress > 0.7:
            return AIRecommendation(
                ai_name=self.name,
                priority=self.priority,
                action="ACTIVATE_CALMING_PROTOCOL",
                parameters={"lighting": "warm", "entertainment": "nature_sounds"},
                confidence=0.75,
                reasoning=f"Average stress level at {avg_stress:.2f}"
            )
        
        return AIRecommendation(
            ai_name=self.name,
            priority=self.priority,
            action="NORMAL_PSYCH_SUPPORT",
            confidence=0.8,
            reasoning="Psychological indicators within acceptable range"
        )


class EmergencyDecisionAI(AIAgent):
    """Makes emergency evacuation and critical decisions"""
    
    def __init__(self):
        super().__init__("Emergency Decision AI", Priority.EMERGENCY)
    
    def process(self, sensor_data: SensorData, users: List[UserProfile]) -> AIRecommendation:
        # Check for evacuation conditions
        if sensor_data.hull_breach and sensor_data.external_pressure < 1.5:
            # Hull breach AND external environment survivable
            return AIRecommendation(
                ai_name=self.name,
                priority=self.priority,
                action="RECOMMEND_EVACUATION",
                confidence=0.92,
                reasoning="Hull breach detected with survivable external environment"
            )
        
        if sensor_data.fire_detected:
            return AIRecommendation(
                ai_name=self.name,
                priority=self.priority,
                action="FIRE_SUPPRESSION",
                confidence=0.98,
                reasoning="Fire detected - immediate suppression required"
            )
        
        return AIRecommendation(
            ai_name=self.name,
            priority=self.priority,
            action="MAINTAIN_SHELTER",
            confidence=0.85,
            reasoning="No evacuation conditions met"
        )


class AIDecisionEngine:
    """Coordinates all AI agents and resolves conflicts"""
    
    def __init__(self):
        self.agents = [
            EnvironmentRiskAI(),
            ResourceManagementAI(),
            HealthFatigueAI(),
            PsychologyAI(),
            EmergencyDecisionAI()
        ]
        self.heartbeat_counter = 0
        logger.info("AI Decision Engine initialized with 5 agents")
    
    def process_all(self, sensor_data: SensorData, users: List[UserProfile]) -> List[AIRecommendation]:
        """Get recommendations from all AI agents"""
        recommendations = []
        
        try:
            for agent in self.agents:
                rec = agent.process(sensor_data, users)
                recommendations.append(rec)
                logger.debug(f"{agent.name}: {rec.action} (confidence: {rec.confidence})")
            
            self.heartbeat_counter = 0  # Reset on successful cycle
            
        except Exception as e:
            logger.error(f"AI processing error: {e}")
            self.heartbeat_counter += 1
            
        return recommendations
    
    def resolve_conflicts(self, recommendations: List[AIRecommendation]) -> AIRecommendation:
        """
        Resolve conflicts between AI agents using priority hierarchy
        Returns the highest priority recommendation
        """
        # Sort by priority (lower enum value = higher priority)
        sorted_recs = sorted(recommendations, key=lambda r: r.priority.value)
        
        # Log conflicts if they exist
        critical_recs = [r for r in sorted_recs if r.priority.value <= Priority.HEALTH.value]
        if len(critical_recs) > 1:
            logger.warning(f"Conflict detected between {len(critical_recs)} high-priority agents")
            for rec in critical_recs:
                logger.warning(f"  - {rec.ai_name}: {rec.action}")
        
        # Return highest priority recommendation
        winner = sorted_recs[0]
        logger.info(f"Meta-Arbitrator selected: {winner.ai_name} - {winner.action}")
        return winner


# ============================================
# DIGITAL LOGIC SAFETY FILTER
# ============================================

class DigitalLogicSafety:
    """Hardware-level safety rules that override AI decisions"""
    
    def __init__(self):
        self.current_state = FSMState.NORMAL
        logger.info("Digital Logic Safety Layer initialized")
    
    def filter_command(self, ai_intent: AIRecommendation, sensor_data: SensorData) -> Tuple[bool, List[Command]]:
        """
        Check AI intent against hard safety rules
        Returns (approved: bool, safe_commands: List[Command])
        """
        safe_commands = []
        
        # HARD RULE 1: Never open hatches if external pressure dangerous
        if "OPEN" in ai_intent.action and sensor_data.external_pressure > 2.0:
            logger.critical("DLD BLOCKED: Cannot open hatch - external pressure unsafe")
            safe_commands.append(Command(
                target="user_alert",
                action="DISPLAY_WARNING",
                value=None,
                priority="IMMEDIATE"
            ))
            return False, safe_commands
        
        # HARD RULE 2: If hull breach, seal all bulkheads immediately
        if sensor_data.hull_breach:
            logger.critical("HULL BREACH - DLD OVERRIDE ACTIVE")
            safe_commands.extend([
                Command("bulkheads", "SEAL_ALL", priority="IMMEDIATE"),
                Command("alarm", "SOUND", priority="IMMEDIATE")
            ])
            self.current_state = FSMState.EMERGENCY
            return True, safe_commands
        
        # HARD RULE 3: Battery thermal runaway protection
        if sensor_data.battery_temp > 80:
            logger.critical("BATTERY OVERHEAT - DLD DISCONNECT CHARGER")
            safe_commands.extend([
                Command("charger", "DISCONNECT", priority="IMMEDIATE"),
                Command("battery_cooling", "ACTIVATE", priority="IMMEDIATE")
            ])
            return True, safe_commands
        
        # HARD RULE 4: Minimum oxygen enforcement
        if sensor_data.o2_percentage < 18:
            logger.critical("O2 CRITICALLY LOW - DLD EMERGENCY INJECTION")
            safe_commands.extend([
                Command("o2_generator", "EMERGENCY_INJECT", priority="IMMEDIATE"),
                Command("o2_generator", "ENABLE", priority="IMMEDIATE")
            ])
            return True, safe_commands
        
        # HARD RULE 5: Fire suppression overrides everything
        if sensor_data.fire_detected:
            logger.critical("FIRE DETECTED - DLD SUPPRESSION ACTIVE")
            safe_commands.extend([
                Command("o2_injection", "STOP", priority="IMMEDIATE"),
                Command("fire_suppressant", "DEPLOY", priority="IMMEDIATE"),
                Command("ventilation", "SEAL_FIRE_SECTOR", priority="IMMEDIATE")
            ])
            self.current_state = FSMState.EMERGENCY
            return True, safe_commands
        
        # If no hard rules violated, approve AI intent
        return True, self._convert_ai_to_commands(ai_intent)
    
    def _convert_ai_to_commands(self, ai_intent: AIRecommendation) -> List[Command]:
        """Convert AI recommendation to actuator commands"""
        commands = []
        
        action_map = {
            "REDUCE_POWER_CONSUMPTION": Command("power", "REDUCE", value=30),
            "RATION_WATER": Command("water_dispenser", "SET_LIMIT", value=2.5),
            "INJECT_EMERGENCY_O2": Command("o2_generator", "INJECT", priority="HIGH"),
            "ACTIVATE_CALMING_PROTOCOL": Command("lighting", "SET_WARM", priority="NORMAL"),
        }
        
        if ai_intent.action in action_map:
            commands.append(action_map[ai_intent.action])
        
        return commands
    
    def update_fsm_state(self, sensor_data: SensorData) -> FSMState:
        """Update Finite State Machine state based on sensor data"""
        if self.current_state == FSMState.NORMAL:
            if (sensor_data.battery_percentage < 50 or 
                sensor_data.water_level_percent < 30 or
                sensor_data.internal_temp > 30):
                self.current_state = FSMState.ALERT
                logger.warning("FSM State: NORMAL → ALERT")
        
        elif self.current_state == FSMState.ALERT:
            if (sensor_data.hull_stress > 80 or
                sensor_data.fire_detected or
                sensor_data.o2_percentage < 19):
                self.current_state = FSMState.EMERGENCY
                logger.error("FSM State: ALERT → EMERGENCY")
            elif self._all_parameters_nominal(sensor_data):
                self.current_state = FSMState.NORMAL
                logger.info("FSM State: ALERT → NORMAL")
        
        elif self.current_state == FSMState.EMERGENCY:
            if sensor_data.battery_percentage < 5:
                self.current_state = FSMState.SURVIVAL_LOCKDOWN
                logger.critical("FSM State: EMERGENCY → SURVIVAL_LOCKDOWN")
            elif sensor_data.hull_breach and sensor_data.external_pressure < 1.5:
                self.current_state = FSMState.EVACUATION
                logger.critical("FSM State: EMERGENCY → EVACUATION")
        
        return self.current_state
    
    def _all_parameters_nominal(self, sensor_data: SensorData) -> bool:
        """Check if all critical parameters are within normal range"""
        return (
            sensor_data.battery_percentage > 60 and
            sensor_data.water_level_percent > 40 and
            18 < sensor_data.internal_temp < 28 and
            sensor_data.o2_percentage > 20
        )


# ============================================
# MAIN CONTROL LOOP
# ============================================

class MESPControlSystem:
    """Main control system coordinator"""
    
    def __init__(self):
        self.sensor_manager = SensorManager()
        self.ai_engine = AIDecisionEngine()
        self.safety_layer = DigitalLogicSafety()
        self.users: List[UserProfile] = []
        self.running = False
        logger.info("="*60)
        logger.info("MESP Control System Initialized")
        logger.info("="*60)
    
    def add_user(self, user: UserProfile):
        """Register a new user to the system"""
        self.users.append(user)
        logger.info(f"User registered: {user.name} (ID: {user.user_id})")
    
    def execute_commands(self, commands: List[Command]):
        """Execute actuator commands - Interface with hardware here"""
        for cmd in commands:
            logger.info(f"ACTUATOR: {cmd.target}.{cmd.action}({cmd.value}) [Priority: {cmd.priority}]")
            # In production: send commands to actual hardware
            # hardware_interface.send_command(cmd)
    
    def run(self, duration_seconds: Optional[int] = None):
        """
        Main control loop
        Runs at 10Hz (100ms cycle time)
        """
        self.running = True
        cycle_time = 1.0 / MAIN_LOOP_FREQUENCY_HZ
        start_time = time.time()
        cycle_count = 0
        
        logger.info(f"Starting main control loop at {MAIN_LOOP_FREQUENCY_HZ}Hz")
        
        try:
            while self.running:
                cycle_start = time.time()
                
                # ============================================
                # PHASE 1: SENSOR DATA ACQUISITION
                # ============================================
                raw_sensor_data = self.sensor_manager.acquire_all_sensors()
                
                # ============================================
                # PHASE 2: DATA VALIDATION & FILTERING
                # ============================================
                validated_data = self.sensor_manager.validate_and_filter(raw_sensor_data)
                
                if len(validated_data.failed_sensors) > 0:
                    logger.warning(f"Failed sensors: {validated_data.failed_sensors}")
                
                # ============================================
                # PHASE 3: CYBERSECURITY VERIFICATION
                # ============================================
                # In production: verify data integrity, check for spoofing
                # if not verify_data_integrity(validated_data):
                #     logger.critical("DATA INTEGRITY BREACH")
                #     continue
                
                # ============================================
                # PHASE 4: AI DECISION MAKING
                # ============================================
                ai_recommendations = self.ai_engine.process_all(validated_data, self.users)
                
                if self.ai_engine.heartbeat_counter > AI_HEARTBEAT_TIMEOUT:
                    logger.critical("AI UNRESPONSIVE - ACTIVATING SAFE MODE")
                    # Fall back to safe defaults
                
                # ============================================
                # PHASE 5: AI CONFLICT RESOLUTION
                # ============================================
                final_ai_intent = self.ai_engine.resolve_conflicts(ai_recommendations)
                
                # ============================================
                # PHASE 6: DIGITAL LOGIC SAFETY CHECK
                # ============================================
                approved, safe_commands = self.safety_layer.filter_command(
                    final_ai_intent, validated_data
                )
                
                # ============================================
                # PHASE 7: FSM STATE UPDATE
                # ============================================
                system_state = self.safety_layer.update_fsm_state(validated_data)
                
                # ============================================
                # PHASE 8: ACTUATOR CONTROL
                # ============================================
                if safe_commands:
                    self.execute_commands(safe_commands)
                
                # ============================================
                # PHASE 9: LOGGING & TELEMETRY
                # ============================================
                if cycle_count % 10 == 0:  # Log every second
                    logger.info(f"State: {system_state.name} | "
                               f"Temp: {validated_data.internal_temp:.1f}°C | "
                               f"O2: {validated_data.o2_percentage:.1f}% | "
                               f"Battery: {validated_data.battery_percentage:.0f}%")
                
                # ============================================
                # CYCLE TIMING
                # ============================================
                cycle_count += 1
                cycle_duration = time.time() - cycle_start
                
                if cycle_duration > cycle_time:
                    logger.warning(f"Cycle overrun: {cycle_duration*1000:.1f}ms (target: {cycle_time*1000:.1f}ms)")
                else:
                    time.sleep(cycle_time - cycle_duration)
                
                # Check duration limit
                if duration_seconds and (time.time() - start_time) > duration_seconds:
                    logger.info(f"Duration limit reached: {duration_seconds}s")
                    break
                    
        except KeyboardInterrupt:
            logger.info("Control loop interrupted by user")
        finally:
            self.running = False
            logger.info(f"Control loop stopped after {cycle_count} cycles")


# ============================================
# ENTRY POINT
# ============================================

def main():
    """Main entry point for MESP system"""
    import sys
    import io
    
    # Fix Windows console encoding
    if sys.platform == 'win32':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    
    print("=" * 60)
    print("  MESP - Multi-Environment Survival Pod Control System")
    print("  Version 1.0.0")
    print("  AI-Driven, Cyber-Resilient Life Support")
    print("=" * 60)
    print()
    
    # Initialize system
    mesp = MESPControlSystem()
    
    # Register users
    user1 = UserProfile(
        user_id="U001",
        name="Commander Sarah Chen",
        age=42,
        weight_kg=68,
        height_cm=170
    )
    
    user2 = UserProfile(
        user_id="U002",
        name="Engineer Marcus Rodriguez",
        age=35,
        weight_kg=82,
        height_cm=180
    )
    
    mesp.add_user(user1)
    mesp.add_user(user2)
    
    # Run system for 30 seconds (for demo)
    logger.info("Starting mission simulation...")
    mesp.run(duration_seconds=30)
    
    print("\n✅ Mission simulation complete. Check mesp_system.log for details.")


if __name__ == "__main__":
    main()
