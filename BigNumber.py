import math

class BigNumber:
    def __init__(self, coefficient, exponent):
        """
        初始化大数值对象
        
        参数:
        coefficient (float): 底数/系数
        exponent (int): 指数
        """
        # 规范化表示：确保系数在[1, 10)范围内
        if coefficient == 0:
            self.coefficient = 0.0
            self.exponent = 0
        else:
            # 处理系数为负数的情况
            sign = 1 if coefficient >= 0 else -1
            abs_coeff = abs(coefficient)
            
            # 调整系数到[1, 10)范围
            if abs_coeff >= 10 or abs_coeff < 1:
                exp_adjust = math.floor(math.log10(abs_coeff)) if abs_coeff >= 1 else math.floor(math.log10(abs_coeff)) - 1
                abs_coeff /= 10 ** exp_adjust
                exponent += exp_adjust
            
            self.coefficient = sign * abs_coeff
            self.exponent = exponent
    
    def __str__(self):
        """返回数值的字符串表示"""
        if self.coefficient == 0:
            return "0"
        elif self.exponent < 3:
            return f"{self.coefficient * (10**self.exponent):.3f}"
        return f"{self.coefficient:.3f}e{self.exponent}"
    
    def __repr__(self):
        """返回对象的正式表示"""
        return f"BigNumber({self.coefficient}, {self.exponent})"
    
    def to_float(self):
        """转换为浮点数（可能损失精度）"""
        return self.coefficient * (10 ** self.exponent)
    
    def __add__(self, other):
        """加法运算"""
        if not isinstance(other, BigNumber):
            other = BigNumber(other, 0)
        
        # 当两个数差距过大时，直接返回较大的数
        # 如果指数差超过15，则认为差距过大
        if abs(self.exponent - other.exponent) > 15:
            return BigNumber(self.coefficient, self.exponent) if self.exponent > other.exponent else BigNumber(other.coefficient, other.exponent)
        
        # 对齐指数
        min_exp = min(self.exponent, other.exponent)
        self_coeff = self.coefficient * (10 ** (self.exponent - min_exp))
        other_coeff = other.coefficient * (10 ** (other.exponent - min_exp))
        
        result_coeff = self_coeff + other_coeff
        return BigNumber(result_coeff, min_exp)
    
    def __sub__(self, other):
        """减法运算"""
        if not isinstance(other, BigNumber):
            other = BigNumber(other, 0)
        
        # 当两个数差距过大时，直接返回被减数
        # 如果指数差超过15，则认为差距过大
        if abs(self.exponent - other.exponent) > 15:
            return BigNumber(self.coefficient, self.exponent)
        
        # 对齐指数
        min_exp = min(self.exponent, other.exponent)
        self_coeff = self.coefficient * (10 ** (self.exponent - min_exp))
        other_coeff = other.coefficient * (10 ** (other.exponent - min_exp))
        
        result_coeff = self_coeff - other_coeff
        return BigNumber(result_coeff, min_exp)
    
    def __mul__(self, other):
        """乘法运算"""
        if not isinstance(other, BigNumber):
            other = BigNumber(other, 0)
        
        result_coeff = self.coefficient * other.coefficient
        result_exp = self.exponent + other.exponent
        return BigNumber(result_coeff, result_exp)
    
    def __truediv__(self, other):
        """除法运算"""
        if not isinstance(other, BigNumber):
            other = BigNumber(other, 0)
        
        if other.coefficient == 0:
            raise ZeroDivisionError("Division by zero")
        
        result_coeff = self.coefficient / other.coefficient
        result_exp = self.exponent - other.exponent
        return BigNumber(result_coeff, result_exp)
    
    def __pow__(self, power):
        """幂运算"""
        if not isinstance(power, BigNumber):
            power = BigNumber(power, 0)
        
        result_coeff = self.coefficient ** power.coefficient
        result_exp = self.exponent * power.coefficient
        return BigNumber(result_coeff, result_exp)
    
    def __eq__(self, other):
        """相等比较"""
        if not isinstance(other, BigNumber):
            other = BigNumber(other, 0)
        
        # 规范化后比较
        norm_self = BigNumber(self.coefficient, self.exponent)
        norm_other = BigNumber(other.coefficient, other.exponent)
        
        return (norm_self.coefficient == norm_other.coefficient and 
                norm_self.exponent == norm_other.exponent)
    
    def __lt__(self, other):
        """小于比较"""
        if not isinstance(other, BigNumber):
            other = BigNumber(other, 0)
        
        # 比较规范化后的值
        norm_self = BigNumber(self.coefficient, self.exponent)
        norm_other = BigNumber(other.coefficient, other.exponent)
        
        if norm_self.exponent == norm_other.exponent:
            return norm_self.coefficient < norm_other.coefficient
        return norm_self.exponent < norm_other.exponent
    
    def __le__(self, other):
        """小于等于比较"""
        return self < other or self == other
    
    def __gt__(self, other):
        """大于比较"""
        return not self <= other
    
    def __ge__(self, other):
        """大于等于比较"""
        return not self < other
    
    def __neg__(self):
        """取负"""
        return BigNumber(-self.coefficient, self.exponent)
    
    def __abs__(self):
        """取绝对值"""
        return BigNumber(abs(self.coefficient), self.exponent)