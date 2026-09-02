"""
Signal Fusion Engine
Combines multiple signals with weighted voting
"""
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from dataclasses import dataclass
from loguru import logger

import os 
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from core.strategy_brain.signal_processors.base_processor import (
    TradingSignal,
    SignalDirection,
    SignalStrength,
)

FIVE_MINUTES = timedelta(minutes=5)


@dataclass
class FusedSignal:
    timestamp: datetime
    direction: SignalDirection
    confidence: float
    score: float
    
    signals: List[TradingSignal]
    weights: Dict[str, float]
    metadata: Dict[str, Any]
    
    @property
    def num_signals(self) -> int:
        return len(self.signals)
    
    @property
    def is_strong(self) -> bool:
        return self.score >= 70.0
    
    @property
    def is_actionable(self) -> bool:
        return self.score >= 60.0 and self.confidence >= 0.6


class SignalFusionEngine:
    def __init__(self):
        self.weights = {
            "SpikeDetection":    0.40,
            "PriceDivergence":   0.30,
            "SentimentAnalysis": 0.20,
            "default":           0.10,
        }
        
        self._signal_history: List[FusedSignal] = []
        self._max_history = 100
        self._fusions_performed = 0
        
        logger.info("Initialized Signal Fusion Engine")
        logger.info(f"Weights: {self.weights}")
    
    def set_weight(self, processor_name: str, weight: float) -> None:
        if not 0.0 <= weight <= 1.0:
            raise ValueError("Weight must be between 0.0 and 1.0")
        self.weights[processor_name] = weight
        logger.info(f"Set weight for {processor_name}: {weight:.2f}")
    
    def fuse_signals(
        self,
        signals: List[TradingSignal],
        min_signals: int = 1,
        min_score: float = 50.0,
    ) -> Optional[FusedSignal]:
        if not signals:
            logger.debug("No signals to fuse")
            return None
        
        if len(signals) < min_signals:
            logger.debug(f"Not enough signals: {len(signals)} < {min_signals}")
            return None
        
        current_time = datetime.now()
        recent_signals = [
            s for s in signals
            if (current_time - s.timestamp) < FIVE_MINUTES
        ]

        num_recent = len(recent_signals)
        if num_recent < min_signals:
            logger.debug(f"Not enough recent signals: {num_recent}")
            return None

        bullish_contrib = 0.0
        bearish_contrib = 0.0
        num_bullish = 0
        num_bearish = 0
        total_conf = 0.0

        default_weight = self.weights.get("default", 0.10)

        for signal in recent_signals:
            weight = self.weights.get(signal.source, default_weight)

            strength_val = signal.strength.value if signal.strength else 2
            strength_factor = strength_val * 0.25

            conf = signal.confidence
            if conf > 1.0:
                conf = 1.0
            elif conf < 0.0:
                conf = 0.0

            total_conf += conf
            contribution = weight * conf * strength_factor

            logger.debug(
                f"Signal {signal.source}: dir={signal.direction}, "
                f"strength={signal.strength.name if signal.strength else 'MISSING'}, "
                f"conf={conf:.3f}, weight={weight:.2f}, str_factor={strength_factor:.3f}, "
                f"contrib={contribution:.6f}"
            )

            # Fast direct direction check supporting both Enum and string types
            sig_dir = signal.direction
            is_bullish = (
                sig_dir == SignalDirection.BULLISH or
                sig_dir == "bullish" or
                sig_dir == "BULLISH" or
                "BULLISH" in str(sig_dir).upper()
            )
            if is_bullish:
                bullish_contrib += contribution
                num_bullish += 1
                logger.debug(f"  → ADDED to BULLISH → current: {bullish_contrib:.6f}")
            else:
                is_bearish = (
                    sig_dir == SignalDirection.BEARISH or
                    sig_dir == "bearish" or
                    sig_dir == "BEARISH" or
                    "BEARISH" in str(sig_dir).upper()
                )
                if is_bearish:
                    bearish_contrib += contribution
                    num_bearish += 1
                    logger.debug(f"  → ADDED to BEARISH → current: {bearish_contrib:.6f}")
                else:
                    logger.warning(f"Ignored unknown direction: {signal.direction!r}")

        total_contrib = bullish_contrib + bearish_contrib
        logger.debug(f"Final: bullish={bullish_contrib:.6f} | bearish={bearish_contrib:.6f} | total={total_contrib:.6f}")

        if total_contrib < 0.0001:
            logger.warning(f"Extremely weak total contribution: {total_contrib:.8f} → fusion skipped")
            return None

        if bullish_contrib >= bearish_contrib:
            direction = SignalDirection.BULLISH
            dominant = bullish_contrib
        else:
            direction = SignalDirection.BEARISH
            dominant = bearish_contrib

        consensus_score = (dominant / total_contrib) * 100.0 if total_contrib > 0 else 0.0

        avg_conf = total_conf / num_recent

        if consensus_score < min_score:
            logger.debug(f"Consensus score too low: {consensus_score:.1f} < {min_score}")
            return None

        fused = FusedSignal(
            timestamp=current_time,
            direction=direction,
            confidence=avg_conf,
            score=consensus_score,
            signals=recent_signals,
            weights=self.weights.copy(),
            metadata={
                "bullish_contrib": round(bullish_contrib, 4),
                "bearish_contrib": round(bearish_contrib, 4),
                "total_contrib": round(total_contrib, 4),
                "num_bullish": num_bullish,
                "num_bearish": num_bearish,
            }
        )
        
        self._fusions_performed += 1
        self._signal_history.append(fused)
        if len(self._signal_history) > self._max_history:
            self._signal_history.pop(0)
        
        logger.info(
            f"Fused {len(recent_signals)} signals → {direction} "
            f"(score={consensus_score:.1f}, conf={avg_conf:.1%})"
        )
        
        return fused
    
    def get_recent_fusions(self, limit: int = 10) -> List[FusedSignal]:
        return self._signal_history[-limit:]
    
    def get_statistics(self) -> Dict[str, Any]:
        if not self._signal_history:
            return {
                "total_fusions": self._fusions_performed,
                "recent_fusions": 0,
                "avg_score": 0.0,
                "avg_confidence": 0.0,
            }
        
        recent = self._signal_history[-20:]
        return {
            "total_fusions": self._fusions_performed,
            "recent_fusions": len(recent),
            "avg_score": sum(f.score for f in recent) / len(recent) if recent else 0.0,
            "avg_confidence": sum(f.confidence for f in recent) / len(recent) if recent else 0.0,
            "weights": self.weights.copy(),
        }


_fusion_engine_instance = None

def get_fusion_engine() -> SignalFusionEngine:
    global _fusion_engine_instance
    if _fusion_engine_instance is None:
        _fusion_engine_instance = SignalFusionEngine()
    return _fusion_engine_instance