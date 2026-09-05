from dataclasses import dataclass, fields  # Добавили fields для интроспекции
from datetime import datetime, date
from typing import Optional


@dataclass
class BoardInfo:
    classCode: str
    exchange: str


@dataclass
class BondInfo:
    ticker: str
    boards = None
    shortName: str = ""
    displayName: str = ""
    type: str = ""
    isin: str = ""
    registrationCode: str = ""
    issuerName: str = ""
    tradingCurrency: str = ""
    faceValue: float = 0.0
    scale: int = 0
    minimumStep: float = 0.0
    accruedInt: float = 0.0
    currencyStepPrice: str = ""
    settleCode: str = ""
    instrumentType: str = ""
    settlementCurrency: str = ""
    settlementDate: Optional[datetime] = None
    maturityDate: Optional[date] = None
    lotSize: float = 0.0
    promoIdx: int = 0
    isQualifiedOnly: bool = False
    isCanShort: bool = False
    baseAsset: str = ""
    qualifiedTestId: int = 0
    qualifiedTestIdTm: int = 0
    availableForUnqualified: bool = False
    currencyNominal: str = ""
    stepPrice: float = 0.0
    isBcsProduct: bool = False
    logoLink: str = ""
    couponsPerYear: int = 0
    couponRate: float = 0.0
    nextCoupon: Optional[datetime] = None
    complexProduct: float = 0.0
    baseAssetFuture: str = ""
    subType: str = ""
    percentTargetCurrent: float = 0.0
    businessSector: str = ""
    peNorm: float = 0.0
    priceTangible: float = 0.0
    epsGrowthRate: float = 0.0
    predictedDps: float = 0.0
    dividendYield: float = 0.0
    priceChangeYear: float = 0.0
    targetPrice: float = 0.0
    mktcap: float = 0.0
    isBlocked: bool = False
    businessSectorId: int = 0
    primaryBoard: str = ""
    secondaryBoards = None
    isCanMargin: bool = False
    isReplacementBond: bool = False
    subTitle: str = ""
    couponTypeName: str = ""
    emissionDate: Optional[date] = None
    excludeTypeFlags: int = 0
    creditRating: str = ""
    liquidityRating: str = ""
    bcsScore: int = 0
    bcsScoreColor: str = ""
    cfi: str = ""
    nrdCode: str = ""
    strike: float = 0.0
    baseAssetSecuritySecCode: str = ""
    baseAssetSecurityClassCode: str = ""
    businessCountry: str = ""
    businessCountryCode: str = ""
    priceChangeHalfYear: float = 0.0
    priceChangeMonth: float = 0.0
    priceChangeEarlyYear: float = 0.0
    excludeTypes = None
    displayNameSecond: str = ""
    firstCurrCode: str = ""
    amortisedMty: bool = False

    @classmethod
    def from_dict(cls, data) -> "BondInfo":
        """Фабричный метод с автоматической фильтрацией лишних ключей."""
        # Получаем список всех полей, которые есть в датаклассе
        class_fields = {f.name for f in fields(cls)}

        # Оставляем только те ключи из словаря, которые объявлены в классе
        kwargs = {k: v for k, v in data.items() if k in class_fields}

        # Парсим вложенный список досок (boards)
        if "boards" in kwargs and isinstance(kwargs["boards"], list):
            kwargs["boards"] = [BoardInfo(**b) for b in kwargs["boards"] if isinstance(b, dict)]

        # Парсим даты из строковых форматов (с проверкой на существование данных)
        if kwargs.get("settlementDate") and isinstance(kwargs["settlementDate"], str):
            kwargs["settlementDate"] = datetime.fromisoformat(kwargs["settlementDate"].replace("Z", "+00:00"))

        if kwargs.get("nextCoupon") and isinstance(kwargs["nextCoupon"], str):
            kwargs["nextCoupon"] = datetime.fromisoformat(kwargs["nextCoupon"].replace("Z", "+00:00"))

        if kwargs.get("maturityDate") and isinstance(kwargs["maturityDate"], str):
            kwargs["maturityDate"] = datetime.strptime(kwargs["maturityDate"], "%Y%m%d").date()

        if kwargs.get("emissionDate") and isinstance(kwargs["emissionDate"], str):
            kwargs["emissionDate"] = date.fromisoformat(kwargs["emissionDate"])

        return cls(**kwargs)
