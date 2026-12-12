package types;

public abstract class Type
{
	/******************************/
	/*  Every type has a name ... */
	/******************************/
	public String name;

	/*************/
	/* isClass() */
	/*************/
	public boolean isClass(){ return false;}

	/*************/
	/* isArray() */
	/*************/
	public boolean isArray(){ return false;}

	public static boolean isValidVarType(Type t)
	{
		return (t instanceof TypeInt) || (t instanceof TypeString) || (t instanceof TypeClass) || (t instanceof TypeArray);
	}

	public static boolean canAssign(Type target, Type source)
	{
		if (target == null || source == null)
		{
			return false;
		}
		if (target == source)
		{
			return true;
		}
		if (target instanceof TypeClass && source instanceof TypeClass)
		{
			return ((TypeClass) source).isSubclassOf((TypeClass) target);
		}
		if (source instanceof TypeNil)
		{
			return target instanceof TypeClass || target instanceof TypeArray;
		}
		if (target instanceof TypeArray && source instanceof TypeArray)
		{
			TypeArray tArr = (TypeArray) target;
			TypeArray sArr = (TypeArray) source;
			return sArr.isAnonymous() && tArr.elementType == sArr.elementType;
		}
		return false;
	}

	public static boolean canCompareEq(Type t1, Type t2)
	{
		if (t1 == null || t2 == null)
		{
			return false;
		}
		if (t1 instanceof TypeInt && t2 instanceof TypeInt)
		{
			return true;
		}
		if (t1 instanceof TypeString && t2 instanceof TypeString)
		{
			return true;
		}
		if (t1 instanceof TypeClass && t2 instanceof TypeClass)
		{
			TypeClass c1 = (TypeClass) t1;
			TypeClass c2 = (TypeClass) t2;
			return c1.isSubclassOf(c2) || c2.isSubclassOf(c1);
		}
		if (t1 instanceof TypeArray && t2 instanceof TypeArray)
		{
			return t1 == t2;
		}
		if (t1 instanceof TypeNil && (t2 instanceof TypeClass || t2 instanceof TypeArray))
		{
			return true;
		}
		if (t2 instanceof TypeNil && (t1 instanceof TypeClass || t1 instanceof TypeArray))
		{
			return true;
		}
		return false;
	}
}
