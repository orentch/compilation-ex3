package ast;

import types.*;

public class AstExpNew extends AstExp
{
	public String type;
	public AstExp size;

	public AstExpNew(String type, AstExp size)
	{
		serialNumber = AstNodeSerialNumber.getFresh();
		this.type = type;
		this.size = size;
	}

	public Type semantMe()
	{
		return null;
	}
}