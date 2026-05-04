from dataclasses import dataclass, field


@dataclass(frozen=True)
class AggregatePassiveActiveTimeseries:
    required_fields: tuple[str, ...] = (
        "date","source_id","universe","asset_class","wrapper","strategy_classification",
        "active_aum","passive_aum","active_net_flow","passive_net_flow","active_return",
        "passive_return","denominator_label","demo_data_flag",
    )
    validation_notes: str = "Synthetic demo monthly input with required denominator and classification labels."


@dataclass(frozen=True)
class FlowDecomposition:
    required_fields: tuple[str, ...] = (
        "active_organic_growth","passive_organic_growth","flow_gap"
    )


@dataclass(frozen=True)
class PassiveCrowdingIndex:
    required_fields: tuple[str, ...] = ("passive_share", "passive_crowding_zscore")


@dataclass(frozen=True)
class ExhibitManifestRecord:
    required_fields: tuple[str, ...] = (
        "exhibit_id","exhibit_title","claim_ids_supported","source_ids","demo_data_flag"
    )


@dataclass(frozen=True)
class RunLogRecord:
    required_fields: tuple[str, ...] = (
        "run_id","timestamp","config_file","input_files","output_files","validation_status","demo_data_flag"
    )
