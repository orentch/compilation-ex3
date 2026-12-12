package ast;

import types.*;

public class AstDecArrayTypedef extends AstDec
{
	public String name;
	public String type;

	public AstDecArrayTypedef(String name, String type)
	{
		serialNumber = AstNodeSerialNumber.getFresh();
		this.name = name;
		this.type = type;
	}

	public Type semantMe()
	{
		return null;
	}
}